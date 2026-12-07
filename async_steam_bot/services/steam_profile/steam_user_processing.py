from typing import Any
from async_steam_bot.models.schemas import SteamUser


class SteamUserProcessing:
    _TRACKED_FIELDS = {
        'online': 'online_status',
        'username': 'username',
        'game': 'current_game',
        'avatar': 'avatar_url',
        'profileurl': 'profile_url',
    }

    @classmethod
    def find_updated_params(
        cls, old_data: SteamUser, new_data: SteamUser) -> list[tuple[str, Any, Any]]:
        changes = []
        for track_key, model_attr in cls._TRACKED_FIELDS.items():
            old_val = getattr(old_data, model_attr)
            new_val = getattr(new_data, model_attr)
            if old_val != new_val:
                if track_key == 'online':
                    old_val = old_data.online_status_text
                    new_val = new_data.online_status_text
                changes.append((track_key, old_val, new_val))
        return changes
