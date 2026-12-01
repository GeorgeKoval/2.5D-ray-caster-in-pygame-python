import pygame
pygame.init()
screen = pygame.display.set_mode((100, 100))
x,y = 0,0
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                x -= 10
            if event.key == pygame.K_d:
                x += 10
            if event.key == pygame.K_w:
                y -= 10
            if event.key == pygame.K_s:
                y += 10
    with open("test.txt", "w") as f:
        f.write(str(x) + " " + str(y))

    pygame.display.flip()
    pygame.time.Clock().tick(10)
