from aiogram.types import (
    InputRichBlockBlockQuotation,
    InputRichBlockDivider,
    InputRichBlockFooter,
    InputRichBlockMathematicalExpression,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichBlockDetails,
    InputRichBlockTable,
    InputRichMessage,
    Message,
    RichBlockTableCell,
    RichTextAnchor,
    RichTextAnchorLink,
    RichTextBold,
    RichTextCode,
    RichTextItalic,
    RichTextSpoiler,
    RichTextSuperscript,
    InputRichBlockList,
    InputRichBlockListItem,
    InputRichBlockPullQuotation,
    CallbackQuery,
    CopyTextButton,
    DisabledButton,
    InputRichBlockButtons,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    Message,
    RichMessageButton,
    RichTextButton,
)
from aiogram.utils.markdown import hide_link

from async_steam_bot.models.schemas import TrackMethod

UNKNOWN_COMMAND = 'Извините, но я не понимаю Вас! Воспользуйтесь командами из списка команд в /help'
INVALID_LINK = 'Некорректные данные, перепроверьте введенную ссылку / SteamID64'
TRACKING_METHOD_SELECTOR = '*Воспользуйтесь предложенными методами отслеживания ниже\\!*'
DELETE_PROMPT = 'Выберите трекер для удаления:'
HELP_TEXT = """
Доступные команды:
/start - перезапуск бота
"""
INPUT_STEAMID_LINK = '**Введите ссылку на Steam профиль**'
LIMIT_EXCEEDED_TEXT = '**Вы не можете добавлять трекеров больше, чем позволяет Ваш лимит\\!**'
DUPLICATE_TRACKER = '*Вы не можете добавить два одинаковых трекера\\!*'
STEAM_API_ERROR = '*Возникла ошибка API\\. Попробуйте ввести данные Steam аккаунта еще раз\\!*'
UNKNOWN_ERROR = '*Произошла неизвестная ошибка\\. Попробуйте повторить действие ещё раз\\.*'
PRIVATE_PROFILE_WARN = '\n\n<b>Обратите внимание, что данный профиль не является публичным. Изменения скрытых параметров профиля невозможно отследить с помощью трекера!</b>'
SUCCESSFUL_DELETE = '**Выбранный трекер успешно удален\\!**'
ALREADY_DELETED = 'Произошла ошибка удаления: данный трекер уже был удален\\. Попробуйте повторить удаление\\!'

def successful_addition_message(steam_id: int, track_type: str, username: str, avatar_url: str):
    track_type = TrackMethod.get_method_display_name(track_type)[2:]
    return f"{hide_link(avatar_url)}✅ Трекер <b>{track_type}</b> для профиля <a href='https://steamcommunity.com/profiles/{steam_id}'>{username}</a> добавлен!"

NO_TRACKERS = InputRichMessage(blocks=[
    InputRichBlockSectionHeading(text = RichTextBold(text = 'У Вас нет активных трекеров!'), size = 4),
InputRichBlockButtons(buttons = [
            RichMessageButton(
                text='➕ ДОБАВИТЬ ТРЕКЕР',
                style='success',
                callback_data='add_tracker'
            ),
        ], align='center'),
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text='📋В МЕНЮ',
                style='primary',
                callback_data='steam_tracking'
            ),
            RichMessageButton(
                text='⚙️ СМЕНИТЬ РЕЖИМ',
                style='primary',
                callback_data='on_start',
            ),
        ], align='center'),
])
METHOD_SWAP_MSG = InputRichMessage(blocks = [
    InputRichBlockSectionHeading(text = RichTextBold(text = 'Выберите один из режимов ниже!'), size = 4),
    InputRichBlockButtons(buttons=[
        RichMessageButton(
            text='🟢STEAM TRACKING🟢',
            style='success',
            callback_data='steam_tracking'
        ),
        RichMessageButton(
            text='🟢SteamID64 Info🟢',
            style='success',
            callback_data='steamid_info'
        )
    ], align='center'),
])


TEMPLATE_MESSAGES = {
    'unknown_command': UNKNOWN_COMMAND,
    'no_trackers': NO_TRACKERS,
    'invalid_link': INVALID_LINK,
    'tracking_method_selector': TRACKING_METHOD_SELECTOR,
    'delete_prompt': DELETE_PROMPT,
    'help': HELP_TEXT,
    'method_swap_message': METHOD_SWAP_MSG,
    'no_current_trakers': NO_TRACKERS,
    'steam_link_input': INPUT_STEAMID_LINK,
    'addition_limit_exceed': LIMIT_EXCEEDED_TEXT,
    'addition_duplicate': DUPLICATE_TRACKER,
    'addition_api_error': STEAM_API_ERROR,
    'addition_invalid_steam_link': INVALID_LINK,
    'unknown_error': UNKNOWN_ERROR,
    'addition_tracker_added': '1',
    'privacy_state_warning': PRIVATE_PROFILE_WARN,
    'deleted': SUCCESSFUL_DELETE,
    'already_deleted': ALREADY_DELETED
}
ONLINE_STATUS = {
        0: "🔴 Оффлайн",
        1: "🟢 Онлайн",
        2: "🔴 Занят",
        3: "🌙 Отошёл",
        4: "💤 Спит",
        5: "🎮 Ищет игру"
    }