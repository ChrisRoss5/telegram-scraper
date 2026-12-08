import ctypes
import os
import json
from datetime import timedelta
import iuliia


def load_config():
    """Load configuration from config.json"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    config_path = os.path.join(project_root, "config.json")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def setup_transliteration_schema(config):
    """Setup transliteration schema based on config"""
    if config.get("transliterate_key") and config.get("transliterate_schema"):
        return iuliia.schemas.get(config["transliterate_schema"])
    return None


def transliterate_text(text: str, schema) -> str:
    """Transliterate text using the provided schema"""
    if not schema or not text:
        return ""
    return schema.translate(text).replace("X", "H").replace("x", "h")


def load_messages(output_json_path):
    """Load messages from JSON file"""
    if not os.path.exists(output_json_path):
        return []
    with open(output_json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_messages(data, output_json_path):
    """Save messages to JSON file"""
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def list_channels(client):
    """List all channels joined by the account"""
    print("\nList of channels joined by account: ")
    async for dialog in client.iter_dialogs():
        print(f"* {dialog.title} (id: {dialog.id})")


def format_date(date, timezone_offset_hours, date_format):
    """Format date with timezone offset"""
    return (date + timedelta(hours=timezone_offset_hours)).strftime(date_format)


def setup_directories(media_folder, media_comments_folder, base_dir=None):
    """Create necessary directories relative to base_dir (or current working directory if None)"""
    if base_dir:
        media_folder = os.path.join(base_dir, media_folder)
        media_comments_folder = os.path.join(base_dir, media_comments_folder)

    os.makedirs(media_folder, exist_ok=True)
    os.makedirs(media_comments_folder, exist_ok=True)


def do_not_disturb_off():
    """True only when Windows confirms Do Not Disturb is off. Any error counts as on."""
    try:
        # WNF_SHEL_QUIETHOURS_ACTIVE_PROFILE_CHANGED: 0 = off, 1 = priority only, 2 = alarms only
        state_name = ctypes.c_uint64(0x0D83063EA3BF1C75)
        stamp = ctypes.c_uint32(0)
        profile = ctypes.c_uint32(0)
        size = ctypes.c_uint32(4)
        status = ctypes.windll.ntdll.NtQueryWnfStateData(
            ctypes.byref(state_name),
            None,
            None,
            ctypes.byref(stamp),
            ctypes.byref(profile),
            ctypes.byref(size),
        )
        return status == 0 and size.value == 4 and profile.value == 0
    except Exception:
        return False


def send_windows_notification(title, message):
    """Sends a native Windows 11 toast notification, only if Do Not Disturb is surely off."""
    if not do_not_disturb_off():
        print("Do Not Disturb is not surely off. Notification skipped.")
        return
    try:
        import win11toast

        win11toast.notify(title, message, duration="long")
        print("Sent crash notification to Windows.")
    except Exception as notify_error:
        print(f"Failed to send Windows notification: {notify_error}")
