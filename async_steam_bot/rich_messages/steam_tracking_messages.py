from async_steam_bot.models.database import Database
from async_steam_bot.models.schemas import UserStats, TrackerWithDetails
from async_steam_bot.services.steam_profile.steam_user_processing import SteamUserProcessing
from aiogram.types import (
    InputRichBlockDivider,
    InputRichBlockDetails,
    RichTextBold,
    RichTextCode,
    InputRichBlockPullQuotation,
    InputRichBlockButtons,
    InputRichBlockParagraph,
    InputRichBlockSectionHeading,
    InputRichMessage,
    RichMessageButton,
    InputRichBlockPhoto, InputMediaPhoto, RichTextUrl,
)
from async_steam_bot.utils_legacy.time_utils import Time
from async_steam_bot.models.schemas import Tracker, TrackMethod

def get_tracking_info(stats: UserStats, username: str) -> InputRichMessage:
    heading = '\u2800' * 8
    vip_status_text = '✅ Активен' if stats.vip_status else '❌ Не активен'
    answer = InputRichMessage(blocks=[
        InputRichBlockSectionHeading(text = RichTextBold(text=f'{heading}STEAM TRACKER'), size = 2),
        InputRichBlockSectionHeading(text = RichTextBold(text='Система мониторинга'), size = 4),
        InputRichBlockDetails(summary = RichTextBold(text='📈ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ'), blocks = [
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = RichTextBold(text = f'👤Пользователь: {username}')),
            InputRichBlockParagraph(text = RichTextBold(text = f'🆔ID: {stats.user_id}')),
            InputRichBlockParagraph(text = RichTextBold(text = f'📊Активных трекеров {stats.tracks_count}/{stats.get_limits()}')),
            InputRichBlockParagraph(text = RichTextBold(text = f'💎VIP статус: {vip_status_text}'))
        ], is_open=False),
        InputRichBlockDetails(summary = RichTextBold(text = '💬ОПИСАНИЕ ТРЕКИНГ СИСТЕМЫ'), blocks = [
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [
                RichTextBold(text = '🔍О СИСТЕМЕ\n\n'),
                "🤖 Режим работы: Парсинг Steam AP\n",
                "⏱️ Проверка каждые",
                RichTextBold(text = ' 30 секунд\n'),
                "🔔 Мгновенные уведомления\n\n",
            ]),
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [
                RichTextBold(text="📊 ПАРАМЕТРЫ:\n\n"),
                RichTextCode(text = '🟢 online '),
                "—  онлайн статус\n",
                RichTextCode(text='🎮 game '),
                "—  текущая игра\n",
                RichTextCode(text='🖼️ avatar '),
                "—  аватарка\n",
                RichTextCode(text='📝 username '),
                "—  никнейм\n",
                RichTextCode(text='🔥 fulltrack '),
                "—  ВСЁ СРАЗУ!\n",
            ], is_open=False),
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [
                RichTextBold(text = '⚡ЛИМИТЫ:\n\n'),
                RichTextBold(text="👤 FREE"),
                " (10 трекеров)\n",
                " └ Базовые параметры\n",
                RichTextBold(text = "👑 VIP"),
                " (25 трекеров)\n",
                " ├ 🔥 FULLTRACK режим\n"
                " └ ⚡ Приоритетные уведомления\n"
            ]),
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [
                RichTextBold(text="🔥 FULLTRACK"),
                " отслеживает:\n\n",
                "✅ Онлайн + Игра + Аватар + Ник\n",
                "✅ 1 трекер вместо 4\n",
                "✅ Приоритетные уведомления\n"
            ]),
            InputRichBlockDivider(),
            InputRichBlockParagraph(text = [
                RichTextBold(text = "📌ПРИМЕРЫ УВЕДОМЛЕНИЙ:\n\n"),
                "🟢 Dragon4ce теперь в сети!\n"
                "🎮 Dragon4ce теперь играет в CS2\n"
                "📝 У пользователя DragonAce изменился никнейм: ✞ DragonAce ✞ → DragonAce\n"
                "🖼️ У пользователя DragonAce обновился аватар!\n"
            ])
        ]),

        InputRichBlockSectionHeading(text = RichTextBold(text = "Подключение уведомлений"), size = 4),
        InputRichBlockParagraph(text = [
            RichTextBold(text = 'Для работы уведомлений требуется подключить их по кнопке ниже!\n')
        ]),
        InputRichBlockPullQuotation(text = [
            RichTextBold(text = "⬇️ ВЫБЕРИТЕ ДЕЙСТВИЕ ⬇️")
        ]),
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text = '📋 МОИ ТРЕКЕРЫ',
                style = 'primary',
                callback_data = 'check_trackers'
            ),
            RichMessageButton(
                text = '⭐ VIP',
                style = 'primary',
                callback_data = 'vip_info'
            ),
        ], align='center'),
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text='❓ ПОМОЩЬ',
                style='primary',
                callback_data='tracker_help'
            ),
            RichMessageButton(
                text='⚙️ СМЕНИТЬ РЕЖИМ',
                style='primary',
                callback_data='on_start',
            ),
        ], align='center'),
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text='🔔ПОДКЛЮЧИТЬ УВЕДОМЛЕНИЯ',
                style='success',
                callback_data='pair_notifications'
            )
        ], align='center'),
    ])
    return answer

def format_one_tracker(item: TrackerWithDetails) -> InputRichBlockDetails:
    tracker = item.tracker
    info = item.steam_user
    online_status = SteamUserProcessing(steam_user=info).get_online_status_text()

    return InputRichBlockDetails(
        summary=[
            RichTextBold(text=f'{info.username}'),
            RichTextBold(text=f' — {TrackMethod.get_method_display_name(name=tracker.track_type)}'),
        ],
        blocks=[
            InputRichBlockPhoto(photo=InputMediaPhoto(media=info.avatar_url)),
            InputRichBlockParagraph(text=[
                RichTextBold(text='👤Никнейм: '),
                f'{info.username}\n',
                RichTextBold(text='📊 Онлайн статус: '),
                f'{online_status}\n',
                RichTextBold(text='🎮 Активность: '),
                f'{info.current_game if info.current_game else "Не играет"}\n',
                RichTextBold(text='🕦 Последний раз в сети: '),
                f'{Time.time_since_last_logoff(lastlogoff_time=info.last_logoff)}\n',
                RichTextBold(text='🆔 SteamID 64: '),
                RichTextCode(text=f'{info.steam_id}\n'),
                RichTextBold(text='🔗 Ссылка на профиль: '),
                RichTextUrl(url=f'https://steamcommunity.com/profiles/{info.steam_id}', text='профиль'),
                ' ',
            ]),
            InputRichBlockButtons(
                buttons=[
                    RichMessageButton(
                        text='➖ УДАЛИТЬ ТРЕКЕР',
                        style='danger',
                        callback_data=f'remove_tracker_{tracker.user_id}_{tracker.steam_id}_{tracker.track_type}',
                    )
                ],
                align='center',
            ),
        ],
    )


def format_tracker_menu(user_trackers: list[TrackerWithDetails]) -> InputRichMessage:
    heading = '\u2800' * 7
    answer_blocks = [InputRichBlockSectionHeading(text = RichTextBold(text = f'{heading}АКТИВНЫЕ ТРЕКЕРЫ'), size=2)]
    for detailised_tracker in user_trackers:
        new_tracker_info = format_one_tracker(detailised_tracker)
        answer_blocks.append(new_tracker_info)
    answer_blocks.extend([
        InputRichBlockButtons(buttons = [
            RichMessageButton(
                text = '➕ ДОБАВИТЬ ТРЕКЕР',
                style = 'success',
                callback_data = 'add_tracker'
            )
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
                callback_data='on_start'
            )
        ], align='center'),
    ])
    return InputRichMessage(blocks = answer_blocks)
