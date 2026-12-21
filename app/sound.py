"""Click-only, local sound cues. Never records, speaks words, or connects to an agent."""
import os
from pathlib import Path
import json

FOLDER=Path(__file__).resolve().parent/'sounds'
def setting():
    import language
    return language.preference_file().with_name('click-coo.json')

def enabled(path=None):
    try:return json.loads((path or setting()).read_text(encoding='utf-8')) is True
    except (ValueError,OSError):return True

def save(value,path=None):
    path=path or setting()
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(bool(value)),encoding='utf-8')
    tmp.replace(path)

def play():
    if os.name!='nt':return False
    import winsound
    try:
        winsound.PlaySound(str(FOLDER/'coo.wav'),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
        return True
    except RuntimeError:return False

def stop():
    if os.name=='nt':
        import winsound
        try:winsound.PlaySound(None,0)
        except RuntimeError:pass
