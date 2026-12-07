import json
from pathlib import Path
ROOT=Path(__file__).parent
DEFAULT={'sound':True,'color':'Blue','difficulty':'Normal'}
def load(name,default):
    try: return json.loads((ROOT/name).read_text())
    except (OSError,ValueError): return default.copy()
def save(name,data):
    (ROOT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False))
def settings(): return {**DEFAULT,**load('settings.json',DEFAULT)}
def scores(): return load('leaderboard.json',[])
def record(name,score,distance):
    rows=scores()+[dict(name=name,score=score,distance=round(distance))]
    rows.sort(key=lambda r:(r['score'],r['distance']),reverse=True)
    save('leaderboard.json',rows[:10])
