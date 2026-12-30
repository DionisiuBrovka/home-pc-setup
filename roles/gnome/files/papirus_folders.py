"""Назначаем значки в GNOME Files, сохраняя пользовательский выбор."""

import json
import sys
from pathlib import Path

from gi.repository import Gio

home = Path(sys.argv[1])
icons = json.loads(sys.argv[2])
folders = json.loads(sys.argv[3])
places = home / ".local/share/icons/Papirus/48x48/places"

for name, suffix in icons.items():
    path = home / name
    if name not in folders or not path.is_dir() or path.is_symlink():
        continue

    folder = Gio.File.new_for_path(str(path))
    info = folder.query_info("standard::icon,metadata::*", Gio.FileQueryInfoFlags.NONE)
    if info.has_attribute("metadata::custom-icon") or info.has_attribute("metadata::custom-icon-name"):
        continue
    if info.get_icon().get_names()[0] not in ("inode-directory", "folder"):
        continue

    icon = places / f"folder-green-{suffix}.svg"
    if not icon.is_file():
        raise FileNotFoundError(icon)
    folder.set_attribute_string("metadata::custom-icon", icon.as_uri(), Gio.FileQueryInfoFlags.NONE)
    print(name)
