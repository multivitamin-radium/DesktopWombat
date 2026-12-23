"""Opt-out daily version checks. No user configuration leaves the device."""
import json
import re
import time
from urllib.request import urlopen
import language

VERSION = "1.1.0"
PAGE = "https://github.com/multivitamin-radium/DesktopWombat/tree/downloads"
MANIFEST = "https://raw.githubusercontent.com/multivitamin-radium/DesktopWombat/downloads/VERSION"

def newer(value):
    return (isinstance(value, str) and bool(re.fullmatch(r"[0-9]{1,6}(?:[.][0-9]{1,6}){2}", value))
            and tuple(map(int,value.split("."))) > tuple(map(int,VERSION.split("."))))

def path():
    return language.preference_file().with_name("updates.json")

def load():
    try:
        data=json.loads(path().read_text(encoding="utf8"))
        if isinstance(data,dict) and isinstance(data.get("checked",0),(int,float)):
            return data
    except (ValueError,OSError):
        pass
    return {}

def save(data):
    try:
        p=path()
        p.parent.mkdir(parents=True,exist_ok=True)
        tmp=p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data),encoding="utf8")
        tmp.replace(p)
        return True
    except OSError:
        return False

def fetch():
    try:
        with urlopen(MANIFEST,timeout=6) as response:
            value=response.read(64).decode("ascii").strip()
        if re.fullmatch(r"[0-9]{1,6}(?:[.][0-9]{1,6}){2}",value):
            return value
    except (OSError,ValueError):
        pass
    return None
