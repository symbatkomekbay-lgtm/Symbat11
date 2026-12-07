import pygame as p
BG=(20,29,43)
def text(s,value,x,y,size=30,color='white'):
    s.blit(p.font.Font(None,size).render(str(value),True,color),(x,y))
def button(s,label,y):
    r=p.Rect(80,y,320,48)
    p.draw.rect(s,(55,85,115) if not r.collidepoint(p.mouse.get_pos()) else (70,120,155),r,border_radius=10)
    f=p.font.Font(None,30).render(label,True,'white'); s.blit(f,f.get_rect(center=r.center)); return r
