import pygame, math, array
import db, config
from game import Game, COLS, ROWS, CELL, TOP

def main():
    pygame.mixer.pre_init(44100,-16,1,512);pygame.init()
    screen=pygame.display.set_mode((COLS*CELL,ROWS*CELL+TOP));pygame.display.set_caption('TSIS 4 | Snake')
    font=pygame.font.Font(None,27);big=pygame.font.Font(None,48);clock=pygame.time.Clock()
    settings=config.load(); name=''; state='menu'; error=''; game=None; best=0; rows=[]; running=True
    sound=None
    if pygame.mixer.get_init():
        rate,_,channels=pygame.mixer.get_init();samples=array.array('h',(int(3500*math.sin(2*math.pi*660*i/rate)) for i in range(int(rate*.08)) for _ in range(channels)));sound=pygame.mixer.Sound(buffer=samples)
    def beep():
        if sound and settings['sound']:sound.play()
    def start():
        nonlocal state,game,best,error
        if not name.strip():error='Enter a username first';return
        try:db.init();best=db.best(name.strip())
        except Exception as e:error='Database unavailable. Check README setup.';return
        game=Game();state='game';error=''
    def leaderboard():
        nonlocal state,rows,error
        state='leaderboard';error='';rows=[]
        try:db.init();rows=db.top()
        except Exception:error='Database unavailable. Check README setup.'
    def text(t,x,y,f=font,c='white'):screen.blit(f.render(str(t),True,c),(x,y))
    while running:
        screen.fill((22,30,35));buttons=[]
        def button(label,y,action,x=160,w=280):
            r=pygame.Rect(x,y,w,42);pygame.draw.rect(screen,(45,80,75),r,border_radius=8);text(label,x+12,y+10);buttons.append((r,action))
        if state=='menu':
            text('SNAKE / TSIS 4',130,40,big);text('Username (type here):',100,115);pygame.draw.rect(screen,(60,75,80),(100,145,400,42),border_radius=5);text(name+'|',110,155)
            button('Play',210,'play');button('Leaderboard',265,'leaderboard');button('Settings',320,'settings');button('Quit',375,'quit')
        elif state=='game':
            old=game.score;game.update(pygame.time.get_ticks())
            if game.score!=old:beep()
            game.draw(screen,font,settings,best)
            if game.over:
                state='over';error=''
                try:db.save(name.strip(),game.score,game.level);best=max(best,game.score)
                except Exception:error='Result not saved: database unavailable.'
        elif state=='over':
            text('GAME OVER',170,65,big);text(f'Score: {game.score}   Level: {game.level}',160,150);text(f'Personal best: {best}',160,185);button('Retry',260,'play');button('Main Menu',320,'menu')
        elif state=='leaderboard':
            text('TOP 10',220,25,big);text('#     Username             Score     Level     Date',15,90)
            for i,(n,s,l,d) in enumerate(rows):
                y=125+i*30;text(i+1,15,y);text(n[:16],55,y);text(s,280,y);text(l,365,y);text(d.strftime('%Y-%m-%d'),440,y)
            button('Back',455,'menu')
        elif state=='settings':
            text('SETTINGS',190,35,big);button('Grid: '+str(settings['grid']),110,'grid');button('Sound: '+str(settings['sound']),165,'sound');text('Snake color (RGB):',100,235)
            for i,k in enumerate('RGB'):
                y=270+i*48;text(k,80,y+8);r=pygame.Rect(120,y,300,30);pygame.draw.rect(screen,(55,65,70),r);pygame.draw.rect(screen,[(220,60,60),(60,220,60),(60,100,240)][i],(120,y,int(settings['color'][i]/255*300),30));buttons.append((r,('rgb',i)))
            pygame.draw.rect(screen,settings['color'],(450,270,60,125));button('Save & Back',440,'menu')
        if error and state!='game':text(error,12,525,c=(255,150,130))
        for e in pygame.event.get():
            if e.type==pygame.QUIT:running=False
            elif e.type==pygame.KEYDOWN:
                if state=='menu':
                    if e.key==pygame.K_BACKSPACE:name=name[:-1]
                    elif e.key==pygame.K_RETURN:start()
                    elif e.unicode.isprintable() and len(name)<50:name+=e.unicode
                elif state=='game':
                    moves={pygame.K_UP:(0,-1),pygame.K_DOWN:(0,1),pygame.K_LEFT:(-1,0),pygame.K_RIGHT:(1,0)}
                    if e.key in moves:game.turn(moves[e.key])
                    elif e.key==pygame.K_ESCAPE:state='menu'
            elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
                for r,a in buttons:
                    if not r.collidepoint(e.pos):continue
                    beep()
                    if a=='play':start()
                    elif a=='leaderboard':leaderboard()
                    elif a=='quit':running=False
                    elif a in ('grid','sound'):settings[a]=not settings[a];config.save(settings)
                    elif isinstance(a,tuple):settings['color'][a[1]]=max(0,min(255,round((e.pos[0]-120)/299*255)));config.save(settings)
                    else:state=a;error=''
                    break
        pygame.display.flip();clock.tick(60)
    pygame.quit()
if __name__=='__main__':main()
