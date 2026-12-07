from enum import Enum

from aiosqlite import Connection

from async_steam_bot.models.schemas import Tracker, SteamUser, TrackerWithDetails
from async_steam_bot.repository.serialized_connections import SerializedConnection
from async_steam_bot.repository.trackers import TrackersRepository
from async_steam_bot.repository.trackers_info import TrackersInfoRepository
from async_steam_bot.repository.user_stats import UserStatsRepository
from async_steam_bot.services.steam_profile.steam_api import SteamAPIService
from async_steam_bot.services.steam_profile.steam_profile_service import SteamProfileService, SteamProfileStatus


class TrackerAddStatus(str, Enum):
    ADDED = 'addition_tracker_added'
    DUPLICATE = 'addition_duplicate'
    API_ERROR = 'api_error'
    INVALID_LINK = 'invalid_steam_link'
    UNKNOWN_ERROR = 'unknown_error'
    LIMIT_EXCEEDED = 'addition_limit_exceed'
    STEAM_LINK_ACCEPTED = 'addition_steam_link_accepted'

class TrackerDeleteStatus(str, Enum):
    DELETED = 'deleted'
    ALREADY_DELETED = 'already_deleted'
    UNKNOWN_ERROR = 'unknown_error'
    NO_TRACKERS = 'no_trackers'

class TrackerService:
    """Сервис (use case) для работы с трекерами пользователя.
    Оркеструет репозитории и обеспечивает атомарность операций
    (добавление/удаление) через общую транзакцию."""

    def __init__(self, connection: SerializedConnection,
                 user_stats_repo: UserStatsRepository,
                 trackers_repo: TrackersRepository,
                 trackers_info_repo: TrackersInfoRepository,
                 steam_profile_service: SteamProfileService,):
        """
        :param connection: обёртка над соединением (открывает транзакции).
        :param user_stats_repo: репозиторий статистики пользователя.
        :param trackers_repo: репозиторий трекеров (GeneralInfo).
        :param trackers_info_repo: репозиторий информации о Steam-профилях (TrackInfo).
        """

        self._connection = connection
        self._user_stats_repo = user_stats_repo
        self._trackers_repo = trackers_repo
        self._trackers_info_repo = trackers_info_repo
        self._steam_profile_service = steam_profile_service

    async def add_tracker_transaction(self, tracker: Tracker, steam_user: SteamUser):

        """
        Атомарно добавляет трекер пользователю.

        Внутри одной транзакции:
            1. Проверяет, нет ли уже такого трекера у пользователя (дубликат).
            2. Проверяет лимит трекеров (VIP/обычный).
            3. Добавляет трекер в GeneralInfo.
            4. Увеличивает счётчик активных трекеров в UserStats.
            5. Добавляет/обновляет информацию о Steam-профиле в TrackInfo.

        :param tracker: объект трекера (user_id, steam_id, track_type).
        :param steam_user: данные Steam-профиля для сохранения в TrackInfo.
        :return: статус операции (ADDED / DUPLICATE / LIMIT_EXCEEDED).
        """

        async def _do(conn: Connection) -> TrackerAddStatus:
            if await self._trackers_repo.check_exists(conn, tracker):
                return TrackerAddStatus.DUPLICATE
            user_stats = await self._user_stats_repo.get_user_stats(conn=conn, user_id=tracker.user_id)
            if not user_stats.can_add_tracks():
                return TrackerAddStatus.LIMIT_EXCEEDED
            await self._trackers_repo.add(conn, tracker)
            await self._user_stats_repo.increase_user_trackers_count(conn, tracker.user_id)
            await self._trackers_info_repo.add_tracker_details(conn, steam_user)
            return TrackerAddStatus.ADDED

        return await self._connection.transaction(func=_do)

    async def delete_tracker_transaction(self, tracker: Tracker):

        """
        Атомарно удаляет трекер пользователя.

        Внутри одной транзакции:
            1. Проверяет, есть ли у пользователя вообще трекеры.
            2. Проверяет, существует ли именно этот трекер.
            3. Удаляет трекер из GeneralInfo.
            4. Уменьшает счётчик активных трекеров в UserStats.

        :param tracker: объект трекера (user_id, steam_id, track_type).
        :return: статус операции (SUCCESSFULLY_DELETED / ALREADY_DELETED / NO_TRACKERS).
        """

        async def _do(conn: Connection):
            user_stats = await self._user_stats_repo.get_user_stats(conn=conn, user_id=tracker.user_id)
            if user_stats.tracks_count == 0:
                return TrackerDeleteStatus.NO_TRACKERS
            if not(await self._trackers_repo.check_exists(conn, tracker)):
                return TrackerDeleteStatus.ALREADY_DELETED
            await self._trackers_repo.delete(conn, tracker)
            await self._user_stats_repo.decrease_user_trackers_count(conn, tracker.user_id)
            return TrackerDeleteStatus.DELETED

        return await self._connection.transaction(func=_do)

    async def prepare_steam_link(self, raw_link: str) -> tuple[TrackerAddStatus, int | None]:
        status, steam_id = await self._steam_profile_service.steam_link_resolving_procedure(raw_link)
        if status == SteamProfileStatus.INVALID_LINK:
            return TrackerAddStatus.INVALID_LINK, None
        if status == SteamProfileStatus.API_ERROR:
            return TrackerAddStatus.API_ERROR, None
        return TrackerAddStatus.STEAM_LINK_ACCEPTED, steam_id

    async def add_tracker_procedure(self, user_id: int, steam_id: int, track_type: str) -> tuple[TrackerAddStatus, SteamUser | None]:
        tracker = Tracker(user_id=user_id, steam_id=steam_id, track_type=track_type)
        steam_user_info = await SteamAPIService(steam_id=steam_id).get_steam_user_info()
        if steam_user_info is None:
            return TrackerAddStatus.API_ERROR, None
        try:
            return await self.add_tracker_transaction(tracker = tracker, steam_user = steam_user_info), steam_user_info
        except Exception:
            return TrackerAddStatus.UNKNOWN_ERROR, None

    async def get_current_user_trackers(self, user_id: int) -> tuple[Tracker] | None:
        return await self._trackers_repo.get_user_trackers_list(user_id=user_id)

    async def get_user_trackers_with_details(self, user_id: int) -> list[TrackerWithDetails]:
        return await self._trackers_repo.get_user_trackers_with_details(user_id=user_id)

    async def tracker_delete_procedure(self, tracker: Tracker) -> TrackerDeleteStatus:
        return await self.delete_tracker_transaction(tracker=tracker)



