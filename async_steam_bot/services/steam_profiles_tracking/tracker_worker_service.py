import asyncio
import logging
from typing import Any, Coroutine

from async_steam_bot.models.schemas import SteamUser
from async_steam_bot.repository.trackers import TrackersRepository
from async_steam_bot.repository.trackers_info import TrackersInfoRepository
from async_steam_bot.services.steam_profile.steam_profile_service import SteamProfileService
from async_steam_bot.services.steam_profile.steam_user_processing import SteamUserProcessing
from async_steam_bot.services.telegram_notifications.notification_service import NotificationService


class TrackerWorkerService:
    def __init__(self,
               trackers_repository: TrackersRepository,
               trackers_info_repository: TrackersInfoRepository,
               steam_profile_service: SteamProfileService,
               notification_service: NotificationService):
        self._trackers_repo = trackers_repository
        self._trackers_info_repository = trackers_info_repository
        self._steam_profile_service = steam_profile_service
        self._notification_service = notification_service

    async def update_all_trackers(self):
        trackers_steamid_list = await self._trackers_info_repository.get_trackers_steam_id_list()
        if not trackers_steamid_list:
            return
        for steam_id in trackers_steamid_list:
            steam_profile_changes, steam_user_info = await self.update_single_user(steam_id=steam_id)
            if steam_profile_changes:
                await self._notification_service.send_notification_to_all_watchers(steam_id=steam_id,
                                                                                   changes=steam_profile_changes,
                                                                                   steam_user_info=steam_user_info)


    async def update_single_user(self, steam_id: str) -> tuple[list[tuple[str, Any, Any]] | None, SteamUser | None]:
        current_steam_profile_info = await self._trackers_info_repository.get_tracker_details(steam_id=int(steam_id))
        status, updated_steam_profile_info = await self._steam_profile_service.get_profile_by_steam_id(steam_id=int(steam_id))
        if not updated_steam_profile_info or not current_steam_profile_info:
            logging.warning(f"SteamAPI или БД вернули None для {steam_id}, пропускаем")
            #TODO: сделать повторные запросы через декоратор
            return None, None
        await self._trackers_info_repository.update_tracker_details(steam_profile_info=updated_steam_profile_info)
        if current_steam_profile_info == updated_steam_profile_info:
            return None, None
        changes = SteamUserProcessing.find_updated_params(old_data=current_steam_profile_info,
                                                          new_data=updated_steam_profile_info)
        return changes, updated_steam_profile_info

    async def database_cleanup(self):
        trackers_steamid_list = await self._trackers_info_repository.get_trackers_steam_id_list()
        for steam_id in trackers_steamid_list:
            steam_id_watchers = await self._trackers_repo.get_steam_id_watchers(steam_id=int(steam_id))
            if not steam_id_watchers:
                await self._trackers_info_repository.delete_tracker_details(steam_id=int(steam_id))
        return

    async def start_polling_loop(self, interval: int = 30) -> None:
        logging.info("Система трекинга инициализирована")
        while True:
            try:
                await self.database_cleanup()
                await self.update_all_trackers()
            except asyncio.CancelledError:
                logging.info("Цикл трекинга остановлен")
                break
            except Exception as e:
                logging.error(f"Ошибка в цикле трекера: {e}", exc_info=True)
            await asyncio.sleep(interval)