import json
from pathlib import Path
PATH=Path(__file__).with_name('settings.json')
DEFAULT={'color':[70,210,110],'grid':True,'sound':True}
def load():
    try:
        data=json.loads(PATH.read_text())
        return {**DEFAULT,**data}
    except (OSError,ValueError):
        return DEFAULT.copy()
def save(settings):
    PATH.write_text(json.dumps(settings,indent=2))
