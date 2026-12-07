import pygame as p, math, array
from racer import Race,COLORS
from persistence import settings,save,scores,record
from ui import text,button,BG
p.mixer.pre_init(22050,-16,1,512); p.init()
s=p.display.set_mode((480,640)); p.display.set_caption('TSIS 3 | Racer'); clock=p.time.Clock(); prefs=settings()
try: beep=p.mixer.Sound(buffer=array.array('h',(int(2500*math.sin(2*math.pi*660*i/22050)) for i in range(2200))))
except (p.error,ValueError): beep=None
def sound():
    if prefs['sound'] and beep:beep.play()
state='menu'; name=''; race=None; running=True
while running:
    dt=min(clock.tick(60)/1000,.05); buttons={}
    s.fill(BG)
    def b(label,y,action):buttons[action]=button(s,label,y)
    if state=='menu':
        text(s,'RACER',150,85,70); text(s,'TSIS 3 | Arcade road course',85,160,28)
        for i,(label,action) in enumerate([('Play','name'),('Leaderboard','leaderboard'),('Settings','settings'),('Quit','quit')]):b(label,230+i*65,action)
    elif state=='name':
        text(s,'Enter username',100,150,42); p.draw.rect(s,'white',(60,230,360,50),2); text(s,name or 'Type your name',75,245); b('Start',320,'start'); b('Back',390,'menu')
    elif state=='settings':
        text(s,'Settings',150,85,48); b('Sound: '+('On' if prefs['sound'] else 'Off'),190,'sound'); b('Car: '+prefs['color'],260,'color'); b('Difficulty: '+prefs['difficulty'],330,'difficulty'); b('Back',440,'menu')
    elif state=='leaderboard':
        text(s,'Top 10',165,45,48); text(s,'Rank / Name / Score / Distance',20,110,28)
        for i,r in enumerate(scores()[:10]):text(s,f'{i+1:2}. {r["name"][:16]:16} {r["score"]:5}   {r["distance"]}m',20,155+i*36,25)
        b('Back',560,'menu')
    elif state=='race':
        race.update(dt); race.draw(s)
        if race.over:record(name,race.total(),race.distance); state='over'
    elif state=='over':
        text(s,'Finished!' if race.won else 'Game Over',125,100,50); text(s,f'Score: {race.total()}',120,200,36); text(s,f'Distance: {int(race.distance)} m',120,245,36); text(s,f'Coins: {race.collected}',120,290,36); b('Retry',380,'start'); b('Main Menu',450,'menu')
    def action(a):
        global state,running,race,name
        if a=='quit':running=False
        elif a=='start':
            if name.strip():race=Race(prefs,sound); state='race'
        elif a in ('sound','color','difficulty'):
            if a=='sound':prefs[a]=not prefs[a]
            else:
                values=list(COLORS) if a=='color' else ['Easy','Normal','Hard']; prefs[a]=values[(values.index(prefs[a])+1)%len(values)]
            save('settings.json',prefs)
        else:state=a
    for e in p.event.get():
        if e.type==p.QUIT:running=False
        elif e.type==p.MOUSEBUTTONDOWN and e.button==1:
            for a,r in buttons.items():
                if r.collidepoint(e.pos):action(a); break
        elif e.type==p.KEYDOWN:
            if state=='name':
                if e.key==p.K_BACKSPACE:name=name[:-1]
                elif e.key==p.K_RETURN:action('start')
                elif e.key==p.K_ESCAPE:state='menu'
                elif e.unicode.isprintable() and len(name)<18:name+=e.unicode
            elif e.key==p.K_ESCAPE:state='menu'
    p.display.flip()
p.quit()
