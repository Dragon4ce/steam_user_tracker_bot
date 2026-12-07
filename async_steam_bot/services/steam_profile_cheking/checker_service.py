from enum import Enum

from async_steam_bot.models.schemas import SteamUser
from async_steam_bot.services.steam_profile.steam_profile_service import SteamProfileService, SteamProfileStatus


class CheckProfileStatus(str, Enum):
    SUCCESSFUL = 'succesful_check'
    INVALID_LINK = 'invalid_steam_link'
    API_ERROR = 'api_error'


class CheckerService:

    def __init__(self, steam_profile_service: SteamProfileService):
        self._steam_profile_service = steam_profile_service

    async def check_steam_id_profile(self, raw_link: str) -> tuple[CheckProfileStatus, SteamUser | None]:
        status, steam_user_info = await self._steam_profile_service.get_profile_by_link(raw_link=raw_link)
        if status == SteamProfileStatus.API_ERROR:
            return CheckProfileStatus.API_ERROR, None
        elif status == SteamProfileStatus.INVALID_LINK:
            return CheckProfileStatus.INVALID_LINK, None
        else:
            return CheckProfileStatus.SUCCESSFUL, steam_user_info
