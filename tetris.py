import pygame
import random
colors = [
    (0, 0, 0),
    (120, 37, 181),
    (100, 179, 179),
    (80, 34, 22),
    (80, 134, 22),
    (180, 34, 22),
    (180, 34, 122),
]

class Figure:
    x = 0
    y = 0

    figures = [
        [[1, 5, 9, 13], [4, 5, 6, 7]],
        [[4, 5, 9, 10], [2, 6, 5, 9]],
        [[6, 7, 9, 10], [1, 5, 6, 10]],
        [[1, 2, 5, 9], [0, 4, 5, 6], [1, 5, 9, 8], [4, 5, 6, 10]],
        [[1, 2, 6, 10], [5, 6, 7, 9], [2, 6, 10, 11], [3, 5, 6, 7]],
        [[1, 4, 5, 6], [1, 4, 5, 9], [4, 5, 6, 9], [1, 5, 6, 9]],
        [[1, 2, 5, 6]],
    ]

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.type = random.randint(0, len(self.figures) - 1)
        self.color = random.randint(1, len(colors) - 1)
        self.rotation = 0

    def image(self):
        return self.figures[self.type][self.rotation]

    def rotate(self):
        self.rotation = (self.rotation + 1) % len(self.figures[self.type])

class Tetris:
    def __init__(self, height, width):
        self.level = 2
        self.score = 0
        self.state = "start"
        self.field = []
        self.height = height
        self.width = width
        self.x = 100
        self.y = 60
        self.zoom = 20
        self.figure = None
        self.next_figure = self._create_figure()

        for i in range(height):
            self.field.append([0 for _ in range(width)])

    def _create_figure(self):
        return Figure(self.width // 2 - 2, 0)

    def spawn_figure(self):
        if self.state == "gameover":
            return
        if self.figure is None:
            self.figure = self.next_figure
            self.figure.x = self.width // 2 - 2
            self.figure.y = 0
            self.next_figure = self._create_figure()
            if self.intersects():
                self.state = "gameover"

    def go_side(self, dx):
        if self.figure is None or self.state != "start":
            return
        old_x = self.figure.x
        self.figure.x += dx
        if self.intersects():
            self.figure.x = old_x

    def rotate(self):
        if self.figure is None or self.state != "start":
            return
        old_rotation = self.figure.rotation
        self.figure.rotate()
        if self.intersects():
            self.figure.rotation = old_rotation

    def go_down(self):
        if self.figure is None or self.state != "start":
            return
        self.figure.y += 1
        if self.intersects():
            self.figure.y -= 1
            self.freeze()

    def go_space(self):
        if self.figure is None or self.state != "start":
            return
        while not self.intersects():
            self.figure.y += 1
        self.figure.y -= 1
        self.freeze()

    def freeze(self):
        for i in range(4):
            for j in range(4):
                if i * 4 + j in self.figure.image():
                    y = i + self.figure.y
                    x = j + self.figure.x
                    if 0 <= y < self.height and 0 <= x < self.width:
                        self.field[y][x] = self.figure.color
        self.break_lines()
        self.figure = None

    def break_lines(self):
        lines_cleared = 0
        for i in range(self.height - 1, -1, -1):
            if 0 not in self.field[i]:
                del self.field[i]
                self.field.insert(0, [0 for _ in range(self.width)])
                lines_cleared += 1
        if lines_cleared:
            self.score += (lines_cleared ** 2) * 100
            self.level = min(10, max(1, 2 + self.score // 500))

    def intersects(self):
        if self.figure is None:
            return False
        for i in range(4):
            for j in range(4):
                if i * 4 + j in self.figure.image():
                    x = j + self.figure.x
                    y = i + self.figure.y
                    if x < 0 or x >= self.width or y >= self.height:
                        return True
                    if y >= 0 and self.field[y][x] > 0:
                        return True
        return False

# --- MAIN ---

pygame.init()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)

size = (400, 500)
screen = pygame.display.set_mode(size)
pygame.display.set_caption("Tetris")

font = pygame.font.SysFont('Calibri', 25, True, False)
font1 = pygame.font.SysFont('Calibri', 65, True, False)

input_active = True
player_name = ""
leaderboard = []
score_recorded = False


done = False
clock = pygame.time.Clock()
fps = 25
game = Tetris(20, 10)
counter = 0
pressing_down = False

while not done:
    screen.fill(WHITE)

    if input_active:
        name_prompt = font.render("Enter Name: " + player_name, True, BLACK)
        screen.blit(name_prompt, (80, 220))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and player_name != "":
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                else:
                    if len(player_name) < 10 and event.unicode.isprintable():
                        player_name += event.unicode
        continue

    if game.figure is None:
        game.spawn_figure()


    counter += 1
    if counter > 100000:
        counter = 0

    if counter % (fps // game.level // 2) == 0 or pressing_down:
        if game.state == "start":
            game.go_down()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                game.rotate()
            if event.key == pygame.K_DOWN:
                pressing_down = True
            if event.key == pygame.K_LEFT:
                game.go_side(-1)
            if event.key == pygame.K_RIGHT:
                game.go_side(1)
            if event.key == pygame.K_SPACE:
                game.go_space()
            if event.key == pygame.K_ESCAPE:
                done = True
            if event.key == pygame.K_r and game.state == "gameover":
                game = Tetris(20, 10)
                score_recorded = False


        if event.type == pygame.KEYUP:
            if event.key == pygame.K_DOWN:
                pressing_down = False

    for i in range(game.height):
        for j in range(game.width):
            pygame.draw.rect(screen, GRAY, [game.x + game.zoom * j, game.y + game.zoom * i, game.zoom, game.zoom], 1)
            if game.field[i][j] > 0:
                pygame.draw.rect(screen, colors[game.field[i][j]],
                                 [game.x + game.zoom * j + 1, game.y + game.zoom * i + 1, game.zoom - 2, game.zoom - 2])

    if game.figure is not None:
        for i in range(4):
            for j in range(4):
                if i * 4 + j in game.figure.image():
                    pygame.draw.rect(screen, colors[game.figure.color],
                                     [game.x + game.zoom * (j + game.figure.x) + 1,
                                      game.y + game.zoom * (i + game.figure.y) + 1,
                                      game.zoom - 2, game.zoom - 2])

    if game.next_figure is not None:
        for i in range(4):
            for j in range(4):
                if i * 4 + j in game.next_figure.image():
                    pygame.draw.rect(screen, colors[game.next_figure.color],
                                     [250 + j * game.zoom, 50 + i * game.zoom, game.zoom - 2, game.zoom - 2])
        screen.blit(font.render("Next:", True, BLACK), [250, 20])

    score_text = font.render("Score: " + str(game.score), True, BLACK)
    screen.blit(score_text, [0, 0])

    if game.state == "gameover":
        overlay_rect = pygame.Rect(60, 170, 280, 240)
        pygame.draw.rect(screen, WHITE, overlay_rect)
        pygame.draw.rect(screen, BLACK, overlay_rect, 2)

        screen.blit(font1.render("Game Over", True, (255, 125, 0)), [85, 185])
        screen.blit(font.render("Press R to Restart", True, BLACK), [100, 260])
        screen.blit(font.render("ESC to Quit", True, BLACK), [120, 290])

        if not score_recorded and player_name:
            leaderboard.append((player_name, game.score))
            leaderboard = sorted(leaderboard, key=lambda x: x[1], reverse=True)[:5]
            score_recorded = True

        screen.blit(font.render("Leaderboard:", True, BLACK), [120, 330])
        for idx, (name, score) in enumerate(leaderboard):
            screen.blit(font.render(f"{idx + 1}. {name}: {score}", True, BLACK), [120, 355 + idx * 20])
    pygame.display.flip()
    clock.tick(fps)
pygame.quit()