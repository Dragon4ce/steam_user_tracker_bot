from enum import Enum

from async_steam_bot.models.schemas import SteamUser
from async_steam_bot.models.steam_links_parsing import LinkType, SteamLink
from async_steam_bot.services.steam_profile.steam_api import SteamAPIService
from async_steam_bot.utilities.steam_links_resolving import SteamLinkResolver


class  SteamProfileStatus(str, Enum):
    OK = "ok"
    INVALID_LINK = "invalid_link"
    API_ERROR = "api_error"

class SteamProfileService:
    async def steam_link_resolving_procedure(self, raw_link: str) -> tuple[SteamProfileStatus, int | None]:
        parsed = SteamLink.parse_steamid_link(raw_link=raw_link)
        if parsed.type is LinkType.INVALID:
            return SteamProfileStatus.INVALID_LINK, None

        steam_id = await SteamLinkResolver(steam_profile_link=parsed).resolve_steam_link()
        if steam_id is None:
            return SteamProfileStatus.API_ERROR, None

        return SteamProfileStatus.OK, int(steam_id)

    async def get_profile_by_link(self, raw_link: str, validated: bool = False) -> tuple[SteamProfileStatus, SteamUser | None]:
        status, steam_id = await self.steam_link_resolving_procedure(raw_link)
        if status != SteamProfileStatus.OK:
            return status, None
        steam_user = await SteamAPIService(steam_id=steam_id).get_steam_user_info()
        if steam_user is None:
            return SteamProfileStatus.API_ERROR, None

        return SteamProfileStatus.OK, steam_user

    async def get_profile_by_steam_id(self, steam_id: int) -> tuple[SteamProfileStatus, SteamUser | None]:
        steam_user = await SteamAPIService(steam_id=steam_id).get_steam_user_info()
        if steam_user is None:
            return SteamProfileStatus.API_ERROR, None
        return SteamProfileStatus.OK, steam_user
