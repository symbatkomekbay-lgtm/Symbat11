import pygame
import math
pygame.init()
W,H,TOP = 900,650,130
screen = pygame.display.set_mode((W,H))
pygame.display.set_caption('Paint')
canvas = pygame.Surface((W,H-TOP))
canvas.fill('white')
font = pygame.font.Font(None, 25)
clock = pygame.time.Clock()
tools = ['Pencil','Rectangle','Circle','Eraser','Clear','Square','Right triangle','Equilateral','Rhombus']
buttons = [pygame.Rect(10+(i%5)*175,8+(i//5)*36,165,30) for i in range(len(tools))]
colors = ['black','red','blue','green','yellow','purple','orange']
swatches = [pygame.Rect(10+i*42,88,32,32) for i in range(len(colors))]
tool, color = 'Pencil','black'
start = last = None

def shape(surface, a, b):
    # Normalize coordinates so shapes can be dragged in any direction.
    if tool == 'Rectangle':
        pygame.draw.rect(surface,color,pygame.Rect(min(a[0],b[0]),min(a[1],b[1]),abs(a[0]-b[0]),abs(a[1]-b[1])),3)
    elif tool == 'Circle':
        radius = int(((a[0]-b[0])**2+(a[1]-b[1])**2)**0.5)
        pygame.draw.circle(surface,color,a,radius,3)

    elif tool == 'Square':
        # Equal width and height, respecting drag direction.
        side = min(abs(b[0]-a[0]), abs(b[1]-a[1]))
        x = a[0] if b[0]>=a[0] else a[0]-side
        y = a[1] if b[1]>=a[1] else a[1]-side
        pygame.draw.rect(surface, color, (x,y,side,side), 3)
    elif tool == 'Right triangle':
        pygame.draw.polygon(surface, color, [a, (a[0],b[1]), b], 3)
    elif tool == 'Equilateral':
        # Rotate the base vector by 60 degrees to get the third vertex.
        dx, dy = b[0]-a[0], b[1]-a[1]
        c = (round(a[0]+dx/2-dy*math.sqrt(3)/2), round(a[1]+dy/2+dx*math.sqrt(3)/2))
        pygame.draw.polygon(surface, color, [a,b,c], 3)
    elif tool == 'Rhombus':
        # Perpendicular diagonals through the center give four equal sides.
        x,y = (a[0]+b[0])//2, (a[1]+b[1])//2
        pygame.draw.polygon(surface, color, [(x,a[1]),(b[0],y),(x,b[1]),(a[0],y)], 3)

def point(pos):
    return (max(0,min(W-1,pos[0])),max(0,min(H-TOP-1,pos[1]-TOP)))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if event.pos[1] < TOP:
                for name, rect in zip(tools,buttons):
                    if rect.collidepoint(event.pos):
                        if name == 'Clear': canvas.fill('white')
                        else: tool = name
                for c,rect in zip(colors,swatches):
                    if rect.collidepoint(event.pos): color = c
            else:
                start = last = point(event.pos)
                if tool in ('Pencil','Eraser'):
                    pygame.draw.circle(canvas,'white' if tool=='Eraser' else color,start,12 if tool=='Eraser' else 3)
        elif event.type == pygame.MOUSEMOTION and start is not None:
            p = point(event.pos)
            if tool in ('Pencil','Eraser'):
                pygame.draw.line(canvas,'white' if tool=='Eraser' else color,last,p,24 if tool=='Eraser' else 5)
            last = p
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and start is not None:
            shape(canvas,start,point(event.pos))
            start = last = None
    screen.fill((220,225,230))
    preview = canvas.copy()
    if start is not None and last is not None:
        shape(preview,start,last)
    screen.blit(preview,(0,TOP))
    for name,rect in zip(tools,buttons):
        pygame.draw.rect(screen,(150,190,240) if name==tool else (245,245,245),rect,border_radius=5)
        screen.blit(font.render(name,True,'black'),(rect.x+8,rect.y+6))
    for c,rect in zip(colors,swatches):
        pygame.draw.rect(screen,c,rect)
        if c==color: pygame.draw.rect(screen,(100,100,100),rect.inflate(6,6),3)
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
