from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.markdown import hide_link

from async_steam_bot.keyboards.to_method_selector import to_method_selector_checker
from async_steam_bot.rich_messages.steam_checker_messages import get_checker_info
from async_steam_bot.rich_messages.template_messages import TEMPLATE_MESSAGES
from async_steam_bot.services.steam_profile_cheking.checker_service import CheckerService, CheckProfileStatus
from async_steam_bot.states.checker_states import UserCheckerState
from async_steam_bot.rich_messages.steam_checker_messages import get_steam_profile_info

router = Router()

@router.callback_query(F.data == 'steamid_info')
async def steamid_info(callback: CallbackQuery):
    answer = get_checker_info()
    await callback.message.edit_text(rich_message=answer)
    await callback.answer()

@router.callback_query(F.data == 'steamid64_check')
async def steamid64_check(
        callback: CallbackQuery,
        state: FSMContext
                          ):
    input_link_message = TEMPLATE_MESSAGES['steam_link_input']
    await state.set_state(UserCheckerState.steamid)
    await callback.message.edit_text(input_link_message,
                                  parse_mode='MarkdownV2')

@router.message(UserCheckerState.steamid)
async def steamid64_check(
        message: Message,
        state: FSMContext, checker_service: CheckerService
        ):
    steamid_input = message.text.strip()
    status, steam_user_info = await checker_service.check_steam_id_profile(raw_link=steamid_input)
    if status != CheckProfileStatus.SUCCESSFUL:
        invalid_link_message = TEMPLATE_MESSAGES['invalid_link']
        await message.answer(text=invalid_link_message, parse_mode='MarkdownV2')
    steam_profile_info = get_steam_profile_info(steam_user_info=steam_user_info)
    keyboard = to_method_selector_checker()
    await message.answer(
            f"{hide_link(steam_user_info.avatar_url)}"
            f"{steam_profile_info}", parse_mode='HTML', reply_markup=keyboard)
    await state.clear()

