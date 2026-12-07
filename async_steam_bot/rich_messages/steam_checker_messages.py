from aiogram.types import (
    InputRichBlockDivider,
    InputRichBlockDetails,
    RichTextBold,
    RichTextCode,
    InputRichBlockButtons,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    RichMessageButton,
)

from async_steam_bot.models.schemas import SteamUser
from async_steam_bot.utilities.validators import TelegramValidator
from async_steam_bot.utilities.time_utils import TimeFormatter


def get_checker_info() -> InputRichMessage:
    answer = InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text = RichTextBold(text = '🎮 STEAM CHECKER'), size = 2),
        InputRichBlockDetails(summary = RichTextBold(text = '🔍 О СИСТЕМЕ'), blocks=[
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = ['🤖 Режим работы:  Парсинг Steam API\n'
                                           '⚡ Скорость ответа: ',
                                            RichTextBold(text = 'до 2 секунд\n'),
                                            '📊 Полная информация об аккаунте'])

        ], is_open=True),
        InputRichBlockDetails(summary = RichTextBold(text='📊 ДОСТУПНЫЕ ДАННЫЕ'), blocks=[
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [RichTextCode(text = '🟢 online'),
                                            '  — онлайн статус\n',
                                            RichTextCode(text='🎮 game'),
                                            '  — текущая игра\n',
                                            RichTextCode(text='📝 username'),
                                            '  — никнейм\n',
                                            RichTextCode(text='🖼️ avatar'),
                                            '  — аватар\n',
                                            RichTextCode(text='🆔 steamid'),
                                            '  — уникальный идентификатор\n',
                                            RichTextCode(text='📅 created'),
                                            '  — дата регистрации\n',
                                            RichTextCode(text='🔗 profile'),
                                            '  — ссылка на профиль\n'])
        ], is_open=True),
        InputRichBlockDetails(summary = RichTextBold(text ='📋 СПОСОБЫ ВВОДА SteamID'), blocks=[
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = ['🔗 Ссылка на профиль\n',
                                            RichTextCode(text = 'https://steamcommunity.com/id/username/'),
                                            '\n🆔 SteamID64\n',
                                            RichTextCode(text = 'https://steamcommunity.com/profiles/steamid64')])
        ], is_open=True),
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text='🟢 ЧЕКЕР АККАУНТА',
                style = 'success',
                callback_data='steamid64_check'
            ),
            RichMessageButton(
                text='⚙️ СМЕНИТЬ РЕЖИМ',
                style = 'success',
                callback_data='on_start'
            )
        ], align='center'),
    ])
    return answer

def get_steam_profile_info(steam_user_info: SteamUser) -> str:

    steam_username = TelegramValidator.escape_markdown(steam_user_info.username)
    profile_online_status = steam_user_info.online_status_text

    if steam_user_info.privacy_state != 3:
        private_profile_answer = (
            f"<b>Данный профиль является приватным или частично скрытым. Доступ к основным данным может быть недоступен!</b>\n\n"
            f"👤 <b>Ник:</b> <b>{steam_username}</b>\n\n"
            f"🆔 <b>SteamID 64:</b> <code>{steam_user_info.steam_id}</code>\n\n"
            f"🔗 <b>Ссылка:</b> <a href='{steam_user_info.profile_url}'>профиль</a>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
        )
        return private_profile_answer
    else:
        time_created = TimeFormatter(steam_user_info.time_created)
        last_logoff = TimeFormatter.time_since_last_logoff(steam_user_info.last_logoff)
        public_profile_answer = (
            f"👤 <b>Ник:</b> <b>{steam_username}</b>\n\n"
            f"<b>Зарегистрирован:</b> {time_created.pretty_time()} <i>— примерно {time_created.past_days_from_registration()} дней назад</i>\n\n"
            f"📊 <b>Статус:</b> {profile_online_status}\n"
            f"🎮 <b>Активность:</b> {steam_user_info.current_game or 'Не играет'}\n"
            f"🕦 <b>Последний раз в сети:</b> {last_logoff}\n"
            f"🆔 <b>SteamID 64:</b> <code>{steam_user_info.steam_id}</code>\n\n"
            f"🔗 <b>Ссылка:</b> <a href='{steam_user_info.profile_url}'>профиль</a>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"<b>Сканирование завершено!</b> ✅"
        )
        return public_profile_answer