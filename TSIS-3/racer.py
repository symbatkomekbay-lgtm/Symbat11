import pygame as p, random, math
from ui import text
COLORS={'Blue':(40,150,255),'Red':(235,70,70),'Green':(55,210,120),'Yellow':(245,205,50)}
class Race:
    def __init__(self,settings,sound):
        self.settings=settings; self.sound=sound
        self.player=p.Rect(220,540,40,70)
        self.enemy=p.Rect(random.randrange(65,375),-80,40,70)
        self.coin=p.Rect(random.randrange(65,390),-30,22,22)
        self.score=0; self.collected=0; self.N=5
        self.weights={1:(255,210,30),2:(190,200,220),3:(255,140,40)}
        self.weight=random.choice(list(self.weights)); self.distance=0; self.finish=3000
        self.objects=[]; self.spawn=0; self.power_spawn=4; self.active=None; self.timer=0; self.slow=0; self.bonus=0; self.over=False; self.won=False; self.scroll=0; self.notice=''; self.notice_time=0; self.checkpoint=0
    def total(self): return self.score*10+int(self.distance)+self.bonus
    def add(self,kind):
        lanes=[120,240,360]; random.shuffle(lanes)
        for x in lanes:
            r=p.Rect(x-23,-85,46,65 if kind=='traffic' else 28)
            if not any(r.inflate(30,100).colliderect(o['r']) for o in self.objects) and not r.inflate(30,100).colliderect(self.enemy) and not r.colliderect(self.player):
                self.objects.append(dict(kind=kind,r=r,x=x,age=0,y=float(r.y))); return
    def hit(self):
        if self.active=='Shield': self.active=None; self.sound(); return
        self.over=True
    def update(self,dt):
        if self.over:return
        keys=p.key.get_pressed(); self.player.x+=round(6*(keys[p.K_RIGHT]-keys[p.K_LEFT])*dt*60); self.player.clamp_ip(p.Rect(60,0,360,640))
        if self.active=='Nitro':
            self.timer-=dt
            if self.timer<=0:self.active=None
        self.slow=max(0,self.slow-dt); self.notice_time=max(0,self.notice_time-dt)
        boost=1.65 if self.active=='Nitro' else 1; boost*=.55 if self.slow else 1
        self.distance=min(self.finish,self.distance+35*boost*dt); self.scroll=(self.scroll+5*boost*dt*60)%80
        cp=int(self.distance//1000)
        if cp>self.checkpoint:self.checkpoint=cp; self.bonus+=100; self.notice='Checkpoint reached!'; self.notice_time=2
        factor={'Easy':.8,'Normal':1,'Hard':1.3}[self.settings['difficulty']]
        speed=(5+self.collected//self.N)*factor*boost
        self.enemy.y+=round(speed*dt*60); self.coin.y+=round(4*boost*dt*60)
        if self.enemy.top>640:self.enemy.topleft=(random.randrange(65,375),-80)
        if self.player.colliderect(self.coin):self.score+=self.weight; self.collected+=1; self.coin.y=641; self.sound()
        if self.coin.top>640:self.coin.topleft=(random.randrange(65,390),-random.randint(30,200)); self.weight=random.choice(list(self.weights))
        if self.player.colliderect(self.enemy):self.hit(); self.enemy.y=-100
        self.spawn-=dt; self.power_spawn-=dt
        if self.spawn<=0:
            self.add(random.choice(['traffic','barrier','oil','pothole','moving','bump','strip'])); self.spawn=max(.65,2.4-self.distance/1800)/factor
        if self.power_spawn<=0:self.add(random.choice(['Nitro','Shield','Repair'])); self.power_spawn=7
        for o in self.objects[:]:
            if o not in self.objects:continue
            k=o['kind']; r=o['r']; o['age']+=dt; o['y']+=speed*60*dt; r.y=int(o['y'])
            if k=='moving':r.centerx=int(o['x']+35*math.sin(o['age']*3))
            if r.top>640 or (k in ('Nitro','Shield','Repair') and o['age']>6):self.objects.remove(o); continue
            if not self.player.colliderect(r):continue
            self.objects.remove(o)
            if k in ('Nitro','Shield','Repair'):
                if self.active is None:
                    self.bonus+=50; self.sound()
                    if k=='Repair':
                        targets=[a for a in self.objects if a['kind'] in ('traffic','barrier','moving','oil','pothole','bump')]
                        if targets:self.objects.remove(min(targets,key=lambda a:abs(a['r'].y-self.player.y)))
                        else:self.enemy.y=-100
                        self.slow=0; self.notice='Repair: obstacle cleared'; self.notice_time=2
                    else:self.active=k; self.timer=4 if k=='Nitro' else 0
            elif k=='strip':
                if self.active is None:self.active='Nitro'; self.timer=4
            elif k in ('oil','pothole','bump'):self.slow=1.5
            else:self.hit()
        if self.distance>=self.finish and not self.over:self.won=True; self.over=True
    def draw(self,s):
        s.fill((40,120,65)); p.draw.rect(s,(65,65,70),(60,0,360,640))
        for x in (177,297):
            for y in range(-80,640,80):p.draw.rect(s,(230,230,230),(x,y+int(self.scroll),5,40))
        def car(r,c):
            p.draw.rect(s,c,r,border_radius=8); p.draw.rect(s,(180,220,235),(r.x+6,r.y+12,28,15))
        car(self.player,COLORS[self.settings['color']]); car(self.enemy,(230,60,60))
        p.draw.circle(s,self.weights[self.weight],self.coin.center,11); text(s,self.weight,self.coin.centerx-4,self.coin.centery-7,20,'black')
        palette={'barrier':'orange','moving':'orange','oil':'black','pothole':'black','bump':'gray','strip':'cyan','Nitro':'cyan','Shield':'dodgerblue','Repair':'lime'}
        for o in self.objects:
            k=o['kind']; r=o['r']
            if k=='traffic':car(r,(220,75,80))
            else:p.draw.rect(s,palette[k],r,border_radius=5); text(s,{'Nitro':'N','Shield':'S','Repair':'R','strip':'>>'}.get(k,k[:3]),r.x+4,r.y+5,20,'white' if k in ('oil','pothole','Shield') else 'black')
        p.draw.rect(s,(20,29,43),(0,0,480,100)); text(s,f'Coins: {self.collected}  Score: {self.total()}',12,8); text(s,f'{int(self.distance)} m / {self.finish} m',12,36,25); text(s,f'Left: {int(self.finish-self.distance)} m',255,36,25)
        label=self.active or 'None'
        if self.active=='Nitro':label+=f' {max(0,self.timer):.1f}s'
        if self.active=='Shield':label+=' (until hit)'
        text(s,'Power: '+label,12,62,25); p.draw.rect(s,'gray',(12,90,456,5)); p.draw.rect(s,'lime',(12,90,int(456*self.distance/self.finish),5))
        if self.notice_time:text(s,self.notice,85,110,26)
