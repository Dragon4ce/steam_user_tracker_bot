import datetime
from aiosqlite import Connection
from async_steam_bot.repository.serialized_connections import SerializedConnection
from async_steam_bot.repository.user_stats import UserStatsRepository


class UserStatsService:

    def __init__(self, connection: SerializedConnection, user_stats_repo: UserStatsRepository):
        self._connection = connection
        self._user_stats_repo = user_stats_repo

    async def add_user_stats(self, user_id: int, username: str, start_time: str):
        async def _do(conn: Connection):
            await self._user_stats_repo.start_add_to_user_stats(user_id = user_id, conn=conn)
            await self._user_stats_repo.start_add_to_bot_users(user_id = user_id, username=username, start_time=start_time, conn=conn)
        return await self._connection.transaction(_do)
