from aiogram import Bot
from aiogram.types import URLInputFile

from async_steam_bot.models.schemas import SteamUser
from async_steam_bot.repository.trackers import TrackersRepository
from async_steam_bot.rich_messages.notification_messages import format_notifier_message


class NotificationService:
    def __init__(self, telegram_bot: Bot, trackers_repository: TrackersRepository):
        self._telegram_bot = telegram_bot
        self._trackers_repository = trackers_repository

    async def send_notification_to_all_watchers(self, steam_id: int, changes: list, steam_user_info: SteamUser):
        steam_id_watchers = await self._trackers_repository.get_steam_id_watchers(steam_id=steam_id)
        avatar = URLInputFile(steam_user_info.avatar_url)
        if not steam_id_watchers:
            print(f"Нет подписчиков для steam_id {steam_id}")
            return

        username = steam_user_info.username

        for user_id, track_types in steam_id_watchers.items():
            if 'fulltrack' in track_types:
                should_send_notification = True
            else:
                should_send_notification = any(track in [c[0] for c in changes] for track in track_types)
            if should_send_notification:
                message = format_notifier_message(changes=changes,
                                                        username=username,
                                                        user_track_types=track_types,
                                                        link=f'https://steamcommunity.com/profiles/{steam_id}'
                                                        )
                try:
                    await self._telegram_bot.send_photo(photo=avatar,
                                         chat_id=user_id,
                                         caption=message,
                                         parse_mode="MarkdownV2")
                    print(f"✅ Уведомление отправлено пользователю {user_id}")
                except Exception as e:
                    print(f"❌ Ошибка отправки пользователю {user_id}: {e}")