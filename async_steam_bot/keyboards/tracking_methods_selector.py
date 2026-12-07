from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from async_steam_bot.models.schemas import TrackMethod


async def tracking_methods_selector(is_vip: bool) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardBuilder()
    methods = TrackMethod.get_tracking_methods(is_vip=is_vip)
    for method in methods:
        keyboard.add(InlineKeyboardButton(text=method.display_name,
                                          callback_data=f'track_{method.name}')
        )
    keyboard.add(InlineKeyboardButton(
        text = '🆙Изменить SteamID',
        callback_data = 'add_tracker'
    ))
    keyboard.add(InlineKeyboardButton(text = '🚫Отменить добавление',
                                      callback_data='cancel_tracker_add'))
    keyboard.adjust(2)
    return keyboard.as_markup()

