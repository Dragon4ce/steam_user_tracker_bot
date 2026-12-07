import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from async_steam_bot.config import TELEGRAM_MAIN_BOT_TOKEN, TELEGRAM_NOTIFIER_BOT_TOKEN, db_path
from async_steam_bot.repository.connections_factory import create_serialized_connection
from async_steam_bot.repository.trackers import TrackersRepository
from async_steam_bot.repository.trackers_info import TrackersInfoRepository
from async_steam_bot.repository.user_stats import UserStatsRepository
from async_steam_bot.routers import menus, steamid_info, steam_tracker, notifier
from async_steam_bot.services.steam_profile.steam_profile_service import SteamProfileService
from async_steam_bot.services.steam_profile_cheking.checker_service import CheckerService
from async_steam_bot.services.steam_profiles_tracking.tracker_service import TrackerService
from async_steam_bot.services.steam_profiles_tracking.tracker_worker_service import TrackerWorkerService
from async_steam_bot.services.steam_profiles_tracking.user_stats_service import UserStatsService
from async_steam_bot.services.telegram_notifications.notification_service import NotificationService


async def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    """Основная функция для запуска поллинга ботов и включения систем трекинга"""

    main_bot = Bot(token=TELEGRAM_MAIN_BOT_TOKEN,
              defaults=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN_V2))
    notifier_bot = Bot(token=TELEGRAM_NOTIFIER_BOT_TOKEN, defaults=DefaultBotProperties(
        parse_mode=ParseMode.MARKDOWN_V2))

    serialized_connection = await create_serialized_connection(db_path=db_path)

    user_stats_repository = UserStatsRepository(connection=serialized_connection)
    trackers_repository = TrackersRepository(connection=serialized_connection)
    trackers_info_repository = TrackersInfoRepository(connection=serialized_connection)

    notification_service = NotificationService(telegram_bot=notifier_bot, trackers_repository=trackers_repository)
    steam_profile_service = SteamProfileService()
    checker_service = CheckerService(steam_profile_service=steam_profile_service)
    user_stats_service = UserStatsService(connection=serialized_connection,
                                          user_stats_repo=user_stats_repository)
    tracker_service = TrackerService(connection=serialized_connection,
                                     trackers_repo=trackers_repository,
                                     trackers_info_repo=trackers_info_repository,
                                     user_stats_repo=user_stats_repository,
                                     steam_profile_service=steam_profile_service,)
    tracker_worker_service = TrackerWorkerService(trackers_repository=trackers_repository,
                                                  trackers_info_repository = trackers_info_repository,
                                                  steam_profile_service = steam_profile_service,
                                                  notification_service = notification_service)



    main_dp = Dispatcher()
    main_dp["steam_profile_service"] = steam_profile_service
    main_dp["user_stats_service"] = user_stats_service
    main_dp["tracker_service"] = tracker_service
    main_dp["checker_service"] = checker_service
    main_dp["notification_service"] = notification_service

    main_dp.include_router(menus.router)
    main_dp.include_router(steamid_info.router)
    main_dp.include_router(steam_tracker.router)


    notifier_dp = Dispatcher()
    notifier_dp["steam_profile_service"] = steam_profile_service
    notifier_dp["user_stats_service"] = user_stats_service
    notifier_dp["tracker_service"] = tracker_service
    notifier_dp["checker_service"] = checker_service
    notifier_dp["notification_service"] = notification_service

    notifier_dp.include_router(notifier.router)

    logging.info('Роутеры подключены')

    asyncio.create_task(tracker_worker_service.start_polling_loop())
    await main_bot.delete_webhook(drop_pending_updates=True)
    await notifier_bot.delete_webhook(drop_pending_updates=True)
    await asyncio.gather(
        main_dp.start_polling(main_bot),
        notifier_dp.start_polling(notifier_bot)
    )
    logging.info('Bots polling started')

if __name__ == '__main__':
    asyncio.run(main())
