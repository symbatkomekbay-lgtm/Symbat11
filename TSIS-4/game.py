import pygame, random
CELL,COLS,ROWS=20,30,24
TOP=80
weights={1:(240,70,70),2:(255,190,30),3:(90,160,255)}
FOOD_LIFETIME=5000

def spawn_food(snake, blocked=()):
    free=[(x,y) for x in range(COLS) for y in range(ROWS) if (x,y) not in snake and (x,y) not in blocked]
    return random.choice(free) if free else None

def inside(p):
    return 0<=p[0]<COLS and 0<=p[1]<ROWS

class Game:
    def __init__(self):
        self.snake=[(10,12),(9,12),(8,12)]
        self.direction=self.pending=(1,0)
        self.score=0; self.level=1; self.over=False
        self.blocks=set(); self.poison=None; self.power=None; self.active=None
        now=pygame.time.get_ticks()
        self.next_power=now+4000; self.next_poison=now+3000; self.last=now
        self.new_food(now)
    def occupied(self):
        return self.blocks | {self.food if hasattr(self,'food') else None,self.poison,self.power[0] if self.power else None}
    def new_food(self,now):
        self.food=spawn_food(self.snake,self.occupied()); self.weight=random.choice(list(weights)); self.expires=now+FOOD_LIFETIME
        if self.food is None: self.over=True
    def turn(self,move):
        if move!=(-self.direction[0],-self.direction[1]): self.pending=move
    def obstacles(self):
        # Keep a clear corridor around the head and its immediate future path.
        hx,hy=self.snake[0]
        protected={(x,y) for x in range(COLS) for y in range(ROWS) if abs(x-hx)+abs(y-hy)<=5}
        candidates=[(x,y) for x in range(1,COLS-1) for y in range(1,ROWS-1) if (x,y) not in protected and (x,y) not in self.snake and (x,y) not in self.occupied()]
        random.shuffle(candidates); self.blocks=set()
        # Isolated blocks cannot form closed walls.
        for p in candidates:
            if all(max(abs(p[0]-q[0]),abs(p[1]-q[1]))>1 for q in self.blocks): self.blocks.add(p)
            if len(self.blocks)>=min(25,self.level*2): break
    def update(self,now):
        if self.over:return
        if self.active and self.active!='Shield' and now>=self.active_until:self.active=None
        if now>=self.expires:self.new_food(now)
        if self.poison and now>=self.poison_until:self.poison=None; self.next_poison=now+3000
        if not self.poison and now>=self.next_poison:
            self.poison=spawn_food(self.snake,self.occupied()); self.poison_until=now+6500
        if self.power and now>=self.power[2]:self.power=None; self.next_power=now+4000
        if not self.power and now>=self.next_power:
            p=spawn_food(self.snake,self.occupied())
            if p:self.power=(p,random.choice(['Boost','Slow','Shield']),now+8000)
        speed=min(30,7+(self.level-1)*2)
        if self.active=='Boost':speed*=1.5
        if self.active=='Slow':speed*=0.55
        if now-self.last<1000/speed:return
        self.last=now; self.direction=self.pending
        head=tuple(a+b for a,b in zip(self.snake[0],self.direction))
        eating=head==self.food
        if head in self.blocks:self.over=True;return
        if not inside(head) or head in (self.snake if eating else self.snake[:-1]):
            if self.active!='Shield':self.over=True;return
            self.active=None
            # Consume shield and redirect to a legal adjacent cell.
            for d in [(0,-1),(0,1),(-1,0),(1,0)]:
                p=tuple(a+b for a,b in zip(self.snake[0],d))
                if inside(p) and p not in self.snake and p not in self.blocks:
                    head=p;self.direction=self.pending=d;break
            else:self.over=True;return
            eating=head==self.food
        self.snake.insert(0,head)
        if eating:
            self.score+=self.weight;self.new_food(now)
            level=1+self.score//4
            if level!=self.level:
                self.level=level
                if level>=3:self.obstacles()
        else:self.snake.pop()
        if head==self.poison:
            self.snake=self.snake[:-2];self.poison=None;self.next_poison=now+3000
            if len(self.snake)<=1:self.over=True
        if self.power and head==self.power[0]:
            self.active=self.power[1];self.active_until=now+5000;self.power=None;self.next_power=now+4000
    def draw(self,screen,font,settings,best):
        screen.fill((22,30,35))
        if settings['grid']:
            for x in range(COLS):pygame.draw.line(screen,(35,45,50),(x*CELL,TOP),(x*CELL,TOP+ROWS*CELL))
            for y in range(ROWS):pygame.draw.line(screen,(35,45,50),(0,TOP+y*CELL),(COLS*CELL,TOP+y*CELL))
        def rect(p,c):pygame.draw.rect(screen,c,(p[0]*CELL+1,p[1]*CELL+TOP+1,CELL-2,CELL-2))
        for p in self.blocks:rect(p,(125,130,145))
        for p in self.snake:rect(p,settings['color'])
        if self.food:rect(self.food,weights[self.weight])
        if self.poison:rect(self.poison,(125,20,35))
        if self.power:rect(self.power[0],{'Boost':(255,145,0),'Slow':(140,90,255),'Shield':(0,220,220)}[self.power[1]])
        now=pygame.time.get_ticks()
        active=self.active or 'None'
        if self.active and self.active!='Shield':active+=f' {max(0,(self.active_until-now)/1000):.1f}s'
        for i,t in enumerate([f'Score: {self.score}   Level: {self.level}   Best: {best}',f'Food: {self.weight} / {max(0,(self.expires-now+999)//1000)}s   Power: {active}']):screen.blit(font.render(t,True,'white'),(10,8+i*30))
