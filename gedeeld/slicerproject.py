"""Change files inside an ElegooSlicer project (3MF). Contains no settings; those are in instellingen.py."""

import json
import zipfile

SETTINGS_FILE = "Metadata/project_settings.config"


def rewrite(path, change):
    """Pass every file in a 3MF through change(name, bytes)."""
    with zipfile.ZipFile(path) as source:
        files = {n: source.read(n) for n in source.namelist()}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data in files.items():
            out.writestr(name, change(name, data))


def apply_settings(path, profile):
    """Override the template settings and mark them as changed, so ElegooSlicer keeps them."""
    def change(name, data):
        if name != SETTINGS_FILE:
            return data
        settings = json.loads(data)
        settings.update(profile.settings)
        settings["different_settings_to_system"][0] = ";".join(sorted(profile.settings))
        return json.dumps(settings, indent=4).encode()
    rewrite(path, change)
