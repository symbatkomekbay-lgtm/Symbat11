import pygame, random
pygame.init()
screen = pygame.display.set_mode((480, 640))
pygame.display.set_caption('Racer')
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)
# Initialize the player, enemy and coin.
player = pygame.Rect(220, 540, 40, 70)
enemy = pygame.Rect(random.randrange(65, 375), -80, 40, 70)
coin = pygame.Rect(random.randrange(65, 390), -30, 22, 22)
score = 0
collected = 0
N = 5
# Coins have different point values and colors.
weights = {1: (255,210,30), 2: (190,200,220), 3: (255,140,40)}
weight = random.choice(list(weights))
running = True
game_over = False
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_over:
            player.center = (240, 575)
            enemy.topleft = (random.randrange(65, 375), -80)
            coin.topleft = (random.randrange(65, 390), -30)
            score, game_over = 0, False
            collected = 0
            weight = random.choice(list(weights))
    if not game_over:
        # Move the car and keep it on the road.
        keys = pygame.key.get_pressed()
        player.x += 6 * (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT])
        player.clamp_ip(pygame.Rect(60, 0, 360, 640))
        # Increase enemy speed after every N collected coins.
        enemy.y += 5 + collected // N
        coin.y += 4
        if enemy.top > 640:
            enemy.topleft = (random.randrange(65, 375), -80)
        if player.colliderect(coin):
            score += weight
            collected += 1
            coin.y = 641
        if coin.top > 640:
            coin.topleft = (random.randrange(65, 390), -random.randint(30, 200))
            weight = random.choice(list(weights))
        if player.colliderect(enemy):
            game_over = True
    screen.fill((40, 120, 65))
    pygame.draw.rect(screen, (65, 65, 70), (60, 0, 360, 640))
    for y in range(-80, 640, 80):
        pygame.draw.rect(screen, (230, 230, 230), (237, y, 6, 40))
    for car, color in [(player, (40, 150, 255)), (enemy, (230, 60, 60))]:
        pygame.draw.rect(screen, color, car, border_radius=8)
        pygame.draw.rect(screen, (180, 220, 235), (car.x+6, car.y+12, 28, 15))
    pygame.draw.circle(screen, weights[weight], coin.center, 11)
    screen.blit(pygame.font.Font(None, 20).render(str(weight), True, 'black'), (coin.centerx-4, coin.centery-7))
    label = font.render(f'Coins: {collected} | Points: {score}', True, 'white')
    screen.blit(label, (470-label.get_width(), 10))
    screen.blit(font.render(f"Speed: {5 + collected // N}", True, "white"), (10, 40))
    if game_over:
        screen.blit(font.render('Game over! Press R', True, 'white'), (125, 300))
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
