from typing import Any, Iterable
from async_steam_bot.utilities.validators import TelegramValidator

def format_notifier_message(
    changes: list[tuple[str, Any, Any]],
    user_track_types: Iterable[str],
    username: str,
    link: str,
) -> str:
    validated = TelegramValidator.escape_markdown
    safe_username = validated(username)
    is_fulltrack = 'fulltrack' in user_track_types
    lines: list[str] = []

    for track_type, old_value, new_value in changes:
        if not is_fulltrack and track_type not in user_track_types:
            continue

        if track_type == 'online':
            if new_value == "🔴 Оффлайн":
                lines.append(f"🔴 Пользователь *[{safe_username}]({link})* вышел из сети\\!")
            elif new_value == "🟢 Онлайн":
                lines.append(f"🟢 Пользователь *[{safe_username}]({link})* теперь в сети\\!")
            else:
                old_text = validated(old_value)
                new_text = validated(new_value)
                lines.append(
                    f"У пользователя *[{safe_username}]({link})* изменился онлайн\\-статус:\n"
                    f"Старый: {old_text}\n"
                    f"Новый: {new_text}"
                )

        elif track_type == 'game':
            if new_value:
                lines.append(f"🎮 *[{safe_username}]({link})* теперь играет в *{validated(str(new_value))}*")
            else:
                lines.append(f"🎮 *[{safe_username}]({link})* больше не играет")

        elif track_type == 'username':
            lines.append(
                f"📝 У пользователя *[{safe_username}]({link})* изменился никнейм: "
                f"*{validated(str(old_value))}* → *{validated(str(new_value))}*"
            )

        elif track_type == 'avatar':
            lines.append(f"🖼️ У *[{safe_username}]({link})* обновился аватар")

        else:
            lines.append(f"📢 У *[{safe_username}]({link})* изменился параметр *{validated(track_type)}*")

    return "\n".join(lines)
