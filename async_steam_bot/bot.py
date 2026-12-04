import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from async_steam_bot.repository.trackers import TrackersRepository
from async_steam_bot.repository.trackers_info import TrackersInfoRepository
from async_steam_bot.routers import menus, steamid_info, steam_tracker, notifier
from async_steam_bot.business_logic.tracker_logic import tracking_system_cycle
from async_steam_bot.config import TELEGRAM_MAIN_BOT_TOKEN, TELEGRAM_NOTIFIER_BOT_TOKEN, db_path
from async_steam_bot.services.steam_profiles_tracking import tracker_service
from async_steam_bot.services.steam_profiles_tracking.tracker_service import TrackerService
from async_steam_bot.services.steam_profiles_tracking.user_stats_service import UserStatsService
from async_steam_bot.repository.connections_factory import create_serialized_connection
from async_steam_bot.repository.user_stats import UserStatsRepository


async def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    """Основная функция для запуска поллинга ботов и включения систем трекинга"""

    main_bot = Bot(token=TELEGRAM_MAIN_BOT_TOKEN,
              defaults=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2))


    serialized_connection = await create_serialized_connection(db_path=db_path)

    user_stats_repository = UserStatsRepository(connection=serialized_connection)
    trackers_repository = TrackersRepository(connection=serialized_connection)
    trackers_info_repository = TrackersInfoRepository(connection=serialized_connection)

    user_stats_service = UserStatsService(connection=serialized_connection,
                                          user_stats_repo=user_stats_repository)

    tracker_service = TrackerService(connection=serialized_connection,
                                     trackers_repo=trackers_repository,
                                     trackers_info_repo=trackers_info_repository,
                                     user_stats_repo=user_stats_repository)



    # notifier_bot = Bot(token=TELEGRAM_NOTIFIER_BOT_TOKEN, defaults=DefaultBotProperties(
    #               parse_mode=ParseMode.MARKDOWN_V2
    #             ))
    main_dp = Dispatcher()
    main_dp["user_stats_service"] = user_stats_service
    main_dp["tracker_service"] = tracker_service
    #notifier_dp = Dispatcher()

    # Подключаем роутеры к основному боту
    main_dp.include_router(menus.router)
    main_dp.include_router(steamid_info.router)
    main_dp.include_router(steam_tracker.router)
    logging.info('Роутеры подключены')

    #notifier_dp.include_router(notifier.router)


    #asyncio.create_task(tracking_system_cycle(bot=notifier_bot))
    await main_bot.delete_webhook(drop_pending_updates=True)
    #await notifier_bot.delete_webhook(drop_pending_updates=True)
    await asyncio.gather(
        main_dp.start_polling(main_bot),
        # notifier_dp.start_polling(notifier_bot)
    )
    logging.info('Bots polling started')

if __name__ == '__main__':
    asyncio.run(main())
