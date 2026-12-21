"""Open the real ChatGPT Dot in a separate Edge app window. No audio capture."""
import json
import os
from pathlib import Path
import re
import subprocess
import webbrowser
import language

HERE = Path(__file__).resolve().parent
HOME = 'https://chatgpt.com/dots'

def checked_url(value):
    if not isinstance(value, str) or not re.fullmatch(
            r'https://chatgpt\.com/dots/[a-zA-Z0-9_~-]{8,256}/?', value):
        raise ValueError('Expected a private https://chatgpt.com/dots/… conversation')
    return value.rstrip('/')

def bind(url, path=None):
    path = path or language.preference_file().with_name('dot.json')
    value = checked_url(url.strip()) if url.strip() else ''
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value), encoding='utf8')
    tmp.replace(path)

def load(path=None):
    path = path or language.preference_file().with_name('dot.json')
    try:
        return checked_url(json.loads(path.read_text(encoding='utf8')))
    except (OSError, ValueError):
        return HOME

def edge_path():
    for key in ('ProgramFiles(x86)', 'ProgramFiles','LOCALAPPDATA'):
        if os.environ.get(key):
            app = Path(os.environ[key])/'Microsoft/Edge/Application/msedge.exe'
            if app.is_file():
                return app

def open_dot(url, call=False, check=False):
    """Only call from an explicit user click. check=True cannot invoke a call."""
    if url != HOME:
        checked_url(url)
    edge = edge_path()
    if not edge or os.name != 'nt':
        return 'manual' if webbrowser.open_new_tab(url) else 'failed'
    args = [str(edge), '--app='+url, '--window-size=465,660']
    helper = HERE/'DotWindow.exe'
    if url == HOME or not helper.is_file():
        subprocess.Popen(args)
        return 'manual'
    mode = 'check' if check else ('call' if call else 'chat')
    try:
        proc = subprocess.run([str(helper), str(edge), url, mode],
                              creationflags=subprocess.CREATE_NO_WINDOW, timeout=16)
    except subprocess.TimeoutExpired:
        return 'manual'
    except OSError:
        subprocess.Popen(args)
        return 'manual'
    if check and proc.returncode >= 10:
        return 'check stopped at stage ' + str(proc.returncode)
    return {0:'requested', 2:'manual', 3:'ready', 4:'opened'}.get(proc.returncode,'failed')

