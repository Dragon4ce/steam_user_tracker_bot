from datetime import datetime

from aiosqlite import Connection
from async_steam_bot.models.schemas import UserStats
from async_steam_bot.repository.base_repo import BaseRepository

class UserStatsRepository(BaseRepository):
    """Репозиторий статистики пользователей (таблица UserStats)."""

    async def start_add_to_user_stats(self, conn: Connection, user_id: int):
        """
        Инициализирует запись статистики для нового пользователя (одиночная запись).

        Вызывается при первом /start. INSERT OR IGNORE — если запись уже есть,
        повторно не создаётся.

        :param user_id: ID пользователя бота.
        """
        await conn.execute(sql="INSERT OR IGNORE INTO UserStats (user_id, active_trackers, vip_status) VALUES (?, ?, ?)",
                                       parameters = (user_id, 0, False))

    async def start_add_to_bot_users(self, conn: Connection, user_id: int, username: str, start_time: str):

        await conn.execute(sql='''INSERT OR IGNORE INTO BotUsers (id, username, start_time) VALUES (?, ?, ?)''',
                             parameters = (user_id, username, start_time))

    async def increase_user_trackers_count(self, conn: Connection, user_id: int):
        """
        Увеличивает счётчик активных трекеров пользователя на 1 (в рамках транзакции).

        :param conn: голое соединение (из transaction), лок уже удерживается снаружи.
        :param user_id: ID пользователя бота.
        """
        await conn.execute("UPDATE UserStats SET active_trackers = active_trackers + 1 WHERE user_id = ?",
                                       (user_id,))
    async def decrease_user_trackers_count(self, conn: Connection, user_id: int):
        """
        Уменьшает счётчик активных трекеров пользователя на 1 (в рамках транзакции).

        :param conn: голое соединение (из transaction), лок уже удерживается снаружи.
        :param user_id: ID пользователя бота.
        """
        await conn.execute("UPDATE UserStats SET active_trackers = active_trackers - 1 WHERE user_id = ?",
                                       (user_id,))

    async def get_user_stats(self, user_id: int, conn: Connection | None = None) -> UserStats | None:
        """
        Возвращает статистику пользователя (в рамках транзакции).

        Используется внутри транзакций для атомарной проверки лимитов.

        :param conn: голое соединение (из transaction), лок уже удерживается снаружи.
        :param user_id: ID пользователя бота.
        :return: UserStats или None, если записи нет.
        """

        sql = "SELECT user_id, active_trackers, vip_status FROM UserStats WHERE user_id = ?"

        if conn is not None:
            async with conn.execute(sql, (user_id,)) as cursor:
                row = await cursor.fetchone()
        else:
            row = await self._connection.fetchone(sql, (user_id,))

        if not row:
            return None

        return UserStats(
            user_id=row['user_id'],
            tracks_count=row['active_trackers'],
            vip_status=bool(row['vip_status']),
        )


    async def get_user_vip_status(self, user_id: int):
        """
        Возвращает VIP-статус пользователя (одиночное чтение, вне транзакции).

        :param user_id: ID пользователя бота.
        :return: True — VIP, False — обычный (или если записи нет).
        """
        user_vip_status = await self._connection.fetchone("SELECT vip_status FROM UserStats WHERE user_id = ?", (user_id,))
        return user_vip_status

