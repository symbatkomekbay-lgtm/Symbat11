import pygame, random
pygame.init()
CELL, COLS, ROWS = 20, 30, 24
TOP = 40
screen = pygame.display.set_mode((COLS*CELL, ROWS*CELL+TOP))
pygame.display.set_caption('Snake')
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)
# Select food only from unoccupied cells inside the board.
def spawn_food(snake):
    free = [(x,y) for x in range(COLS) for y in range(ROWS) if (x,y) not in snake]
    return random.choice(free) if free else None

def reset():
    snake = [(10,12), (9,12), (8,12)]
    return snake, (1,0), spawn_food(snake), 0, False
snake, direction, food, score, over = reset()
# Food values and expiration time (milliseconds).
weights = {1: (240,70,70), 2: (255,190,30), 3: (90,160,255)}
weight = random.choice(list(weights))
FOOD_LIFETIME = 5000
expires = pygame.time.get_ticks() + FOOD_LIFETIME
running = True
while running:
    next_direction = direction
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and over:
                snake, direction, food, score, over = reset()
                next_direction = direction
                weight = random.choice(list(weights))
                expires = pygame.time.get_ticks() + FOOD_LIFETIME
            moves = {pygame.K_UP:(0,-1), pygame.K_DOWN:(0,1), pygame.K_LEFT:(-1,0), pygame.K_RIGHT:(1,0)}
            if event.key in moves:
                move = moves[event.key]
                if move != (-direction[0], -direction[1]):
                    next_direction = move
    if not over:
        # Replace expired food with a new random food.
        if pygame.time.get_ticks() >= expires:
            food = spawn_food(snake)
            weight = random.choice(list(weights))
            expires = pygame.time.get_ticks() + FOOD_LIFETIME
        direction = next_direction
        head = (snake[0][0]+direction[0], snake[0][1]+direction[1])
        eating = head == food
        # Check wall and body collisions; the tail moves unless eating.
        if not (0 <= head[0] < COLS and 0 <= head[1] < ROWS) or head in (snake if eating else snake[:-1]):
            over = True
        else:
            snake.insert(0, head)
            if eating:
                score += weight
                weight = random.choice(list(weights))
                expires = pygame.time.get_ticks() + FOOD_LIFETIME
                food = spawn_food(snake)
                if food is None:
                    over = True
            else:
                snake.pop()
    # Increase speed after every four foods.
    level = 1 + score // 4
    screen.fill((22, 30, 35))
    pygame.draw.rect(screen, (45, 55, 60), (0, TOP, COLS*CELL, ROWS*CELL), 2)
    for x,y in snake:
        pygame.draw.rect(screen, (70, 210, 110), (x*CELL+1,y*CELL+TOP+1,CELL-2,CELL-2))
    if food:
        pygame.draw.circle(screen, weights[weight], (food[0]*CELL+10, food[1]*CELL+TOP+10), 9)
    screen.blit(font.render(f'Score: {score}   Level: {level}   Food: {weight}   Time: {max(0, (expires-pygame.time.get_ticks()+999)//1000)}s', True, 'white'), (12,10))
    if over:
        screen.blit(font.render(('You win!' if food is None else 'Game over!')+' Press R', True, 'white'), (170,250))
    pygame.display.flip()
    clock.tick(min(30, 7 + (level-1)*2))
pygame.quit()
