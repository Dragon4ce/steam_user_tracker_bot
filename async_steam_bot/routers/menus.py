import datetime
import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from async_steam_bot.rich_messages.template_messages import TEMPLATE_MESSAGES
from async_steam_bot.rich_messages.menus_messages import get_start_message
from async_steam_bot.services.steam_profiles_tracking.user_stats_service import UserStatsService


router = Router()

@router.message(Command('start'))

async def start_message(message: Message, user_stats_service: UserStatsService):

    """Вызов главного стартового меню при использовании команды /start с выборами режима работы."""

    try:
        await user_stats_service.add_user_stats(user_id=message.from_user.id,
                                                username = message.from_user.username,
                                                start_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        answer = get_start_message()
    except Exception as error:
        answer = TEMPLATE_MESSAGES['error']
        logging.error(error)
    await message.answer_rich(rich_message=answer)

@router.callback_query(F.data == 'on_start')
async def back_to_start(callback: CallbackQuery):
    answer = TEMPLATE_MESSAGES['method_swap_message']
    await callback.message.edit_text(rich_message=answer)
    await callback.answer()
