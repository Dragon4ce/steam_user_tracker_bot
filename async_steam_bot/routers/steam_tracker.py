from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.utils.markdown import hide_link

from async_steam_bot.rich_messages.steam_tracking_messages import get_tracking_info
from aiogram.fsm.context import FSMContext

from async_steam_bot.services.steam_profiles_tracking.tracker_service import TrackerAddStatus, TrackerDeleteStatus
from async_steam_bot.services.steam_profiles_tracking.tracker_service import TrackerService
from async_steam_bot.services.steam_profiles_tracking.user_stats_service import UserStatsService
from async_steam_bot.states.tracker_states import UserTrackerState
from async_steam_bot.keyboards.tracking_methods_selector import tracking_methods_selector
from async_steam_bot.keyboards.to_method_selector import to_method_selector_tracker
from async_steam_bot.models.database import Database
from async_steam_bot.models.schemas import Tracker
from async_steam_bot.keyboards.add_trackers_error import add_tracking_errors_keyboard
from async_steam_bot.rich_messages.steam_tracking_messages import format_tracker_menu
from async_steam_bot.rich_messages.template_messages import TEMPLATE_MESSAGES, successful_addition_message
from async_steam_bot.utilities.validators import TelegramValidator

router = Router()

@router.callback_query(F.data == 'steam_tracking')

async def show_tracking_menu(callback: CallbackQuery, user_stats_service: UserStatsService):
    user_stats = await user_stats_service.get_user_stats(user_id=callback.from_user.id)
    tracking_menu_message = get_tracking_info(stats=user_stats, username=callback.from_user.username)
    await callback.message.edit_text(rich_message=tracking_menu_message)
    await callback.answer()

@router.callback_query(F.data == 'add_tracker')

async def add_tracker_link_input(callback: CallbackQuery,
                      state: FSMContext, user_stats_service: UserStatsService):
    user_stats = await user_stats_service.get_user_stats(user_id=callback.from_user.id)
    limit_break = user_stats.can_add_tracks()
    if not limit_break:
        limit_break_error_message = TEMPLATE_MESSAGES['LIMIT_EXCEEDED_TEXT']
        await callback.message.answer(text=limit_break_error_message,
                                      parse_mode='MarkdownV2',)
        return
    reply = TEMPLATE_MESSAGES['steam_link_input']
    await state.set_state(UserTrackerState.steam_link)
    await state.update_data(is_vip = user_stats.vip_status)
    await callback.message.edit_text(text=reply, parse_mode='MarkdownV2')
    await callback.answer()

@router.message(UserTrackerState.steam_link)
async def add_tracker_track_type_selector(message: Message,
                                       state: FSMContext, tracker_service: TrackerService):
    # database = Database()
    # steam_id_input = await LinksService(message.text).check_steamid_message()
    # if not steam_id_input:
    #     input_error_msg = "❌ **Неверный SteamID\\. Введите SteamID снова или отмените действие\\!**"
    #     error_keyboard = add_tracking_errors_keyboard()
    #     await message.answer(text = input_error_msg,
    #                          reply_markup=error_keyboard,
    #                          parse_mode = 'MarkdownV2')
    #     return
    # steam_user = await SteamAPIService(steam_id=int(steam_id_input)).get_steam_user_info()
    # if not steam_user:
    #     error_keyboard = add_tracking_errors_keyboard()
    #     error_message = f'_Ошибка обращения к API\\! Проверьте корректность введенного SteamID или отмените действие\\!_'
    #     await message.answer(text = error_message,
    #         reply_markup=error_keyboard,
    #         parse_mode='MarkdownV2')
    #     return
    raw_steam_link = message.text
    addition_state, steamid = await tracker_service.prepare_steam_link(raw_link=raw_steam_link)
    if addition_state != TrackerAddStatus.STEAM_LINK_ACCEPTED:
        input_error_msg = TEMPLATE_MESSAGES[addition_state.value]
        error_keyboard = add_tracking_errors_keyboard()
        await message.answer(text=input_error_msg, reply_markup=error_keyboard, parse_mode = 'MarkdownV2')
        return
    await state.update_data(steamid=steamid)

    # await state.update_data(steamid_input=steam_user)
    # answer =
    # vip_status = await database.check_user_vip(user_id=message.from_user.id)
    # keyboard = await tracking_methods_selector(is_vip=vip_status)
    # await message.answer(text=answer, parse_mode='MarkdownV2', reply_markup=keyboard)
    await state.set_state(UserTrackerState.track_type)
    choose_method_answer = TEMPLATE_MESSAGES['tracking_method_selector']
    vip_status = (await state.get_data())['is_vip']
    keyboard = await tracking_methods_selector(is_vip=vip_status)
    await message.answer(text=choose_method_answer, parse_mode='MarkdownV2', reply_markup=keyboard)


@router.callback_query(UserTrackerState.track_type, F.data.startswith('track_'))

async def add_track_type_selector(callback: CallbackQuery, state: FSMContext, tracker_service: TrackerService):
    track_type = callback.data.split('_')[1]
    steam_id = (await state.get_data())['steamid']
    addition_status, steam_user_info = await tracker_service.add_tracker_procedure(user_id=callback.from_user.id, steam_id=steam_id, track_type=track_type)
    if addition_status != TrackerAddStatus.ADDED:
        input_error_msg = TEMPLATE_MESSAGES[addition_status.value]
        error_keyboard = add_tracking_errors_keyboard()
        await callback.message.edit_text(text=input_error_msg, reply_markup=error_keyboard, parse_mode='MarkdownV2')
        return
    addition_message = successful_addition_message(steam_id, track_type, steam_user_info.username, steam_user_info.avatar_url)
    if steam_user_info.is_private:
        addition_message += TEMPLATE_MESSAGES['privacy_state_warning']
    keyboard = to_method_selector_tracker(additions='add_tracker_finish')
    await callback.message.edit_text(text = addition_message,
                                  reply_markup=keyboard,
                                  disable_web_page_preview=False,
                                  parse_mode='HTML')
    await state.clear()
    await callback.answer()

@router.callback_query(F.data.startswith('cancel_tracker'))

async def cancel_tracking_add(callback: CallbackQuery, state: FSMContext, user_stats_service: UserStatsService):
    await state.clear()
    await show_tracking_menu(callback=callback, user_stats_service=user_stats_service)
    await callback.answer()

@router.callback_query(F.data == 'check_trackers')

async def check_user_trackers(callback: CallbackQuery, tracker_service: TrackerService):
    current_user_trackers = await tracker_service.get_user_trackers_with_details(user_id=callback.from_user.id)
    if not current_user_trackers:
        no_trackers_text = TEMPLATE_MESSAGES['no_trackers']
        await callback.message.edit_text(rich_message=no_trackers_text)
        return
    user_trackers_menu = format_tracker_menu(user_trackers=current_user_trackers)
    await callback.message.edit_text(rich_message=user_trackers_menu)
    await callback.answer()

@router.callback_query(F.data.startswith('remove_tracker')) #remove_tracker_userid_steamid_tracktype

async def remove_user_tracker(callback: CallbackQuery, tracker_service: TrackerService):
    _, _, user_id, steam_id, track_type = map(str, callback.data.split('_'))
    tracker = Tracker(user_id=int(user_id), steam_id=int(steam_id), track_type=track_type)
    delete_status = await tracker_service.tracker_delete_procedure(tracker=tracker)
    if delete_status != TrackerDeleteStatus.DELETED:
        error_message = TEMPLATE_MESSAGES[delete_status.value]
        await callback.message.edit_text(text=error_message, parse_mode='MarkdownV2')
        return
    delete_status_message = TEMPLATE_MESSAGES[delete_status.value]
    keyboard = to_method_selector_tracker(additions='successful_delete')
    await callback.message.edit_text(text=delete_status_message,
                                  reply_markup=keyboard,
                                  parse_mode='MarkdownV2')
    await callback.answer()

@router.callback_query(F.data == 'tracker_help')

async def tracker_help(callback: CallbackQuery):
    answer = 'Воспользуйтесь нашим руководством —\\> [ТЫК](https://teletype.in/@drxgxnace/NF8kji4TjM4)'
    keyboard = to_method_selector_tracker()
    await callback.message.edit_text(text=answer,
                                  reply_markup=keyboard,
                                  parse_mode='MarkdownV2')
    await callback.answer()
@router.callback_query(F.data == 'vip_info')

async def vip_info(callback: CallbackQuery):
    answer = "⭐ VIP информация временно недоступна"
    keyboard = to_method_selector_tracker()
    await callback.message.edit_text(text=answer,
                                  reply_markup=keyboard,
                                  parse_mode='MarkdownV2')
    await callback.answer()
@router.callback_query(F.data == 'pair_notifications')

async def subscribe_notifications(callback: CallbackQuery):
    message = "Подпишитесь на уведомления, перейдя по [ссылке](https://t.me/tracking_notifies_bot)"
    keyboard = to_method_selector_tracker()
    await callback.message.edit_text(text = message,
                                  parse_mode='MarkdownV2',
                                  reply_markup=keyboard)
    await callback.answer()