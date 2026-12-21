"""UI translation and per-Windows-account preference. No credentials."""
import json
import os
from pathlib import Path

def preference_file():
    base = os.environ.get('LOCALAPPDATA') if os.name == 'nt' else os.environ.get('XDG_CONFIG_HOME')
    return (Path(base) if base else Path.home()/'.config')/'WombatKing'/'language.json'

def load(path=None):
    path = path or preference_file()
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return 'zh'
    return value if value in ('zh','en') else 'zh'

def save(locale, path=None):
    if locale not in ('zh','en'):
        raise ValueError('Unsupported language')
    path = path or preference_file()
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(locale),encoding='utf-8')
    tmp.replace(path)

DELAYS=(1,3,6)

def load_delay(path=None):
    path=path or preference_file().with_name('sleep.json')
    try:
        seconds=json.loads(path.read_text(encoding='utf-8'))
    except (ValueError,OSError):
        return 3
    return seconds if type(seconds) is int and seconds in DELAYS else 3

def save_delay(seconds,path=None):
    if type(seconds) is not int or seconds not in DELAYS:
        raise ValueError('Unsupported delay')
    path=path or preference_file().with_name('sleep.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(str(seconds),encoding='utf-8')
    tmp.replace(path)
