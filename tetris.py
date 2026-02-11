import pygame
import random

# 定数設定
COLS = 10
ROWS = 20
BLOCK_SIZE = 30
WIDTH = COLS * BLOCK_SIZE
HEIGHT = ROWS * BLOCK_SIZE
TOP_LEFT_X = 0
TOP_LEFT_Y = 0

# 色の定義 (RGB)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)

# 7種類のテトリミノ形状と色
SHAPES = [
    [[1, 1, 1, 1]],                        # I
    [[1, 1], [1, 1]],                     # O
    [[0, 1, 0], [1, 1, 1]],              # T
    [[1, 0, 0], [1, 1, 1]],              # L
    [[0, 0, 1], [1, 1, 1]],              # J
    [[0, 1, 1], [1, 1, 0]],              # S
    [[1, 1, 0], [0, 1, 1]]               # Z
]

SHAPE_COLORS = [CYAN, YELLOW, MAGENTA, ORANGE, BLUE, GREEN, RED]

class Piece:
    def __init__(self, x, y, shape_idx):
        self.x = x
        self.y = y
        self.shape = SHAPES[shape_idx]
        self.color = SHAPE_COLORS[shape_idx]
        self.rotation = 0

def create_grid(locked_positions={}):
    grid = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLS):
            if (x, y) in locked_positions:
                grid[y][x] = locked_positions[(x, y)]
    return grid

def convert_shape_format(piece):
    positions = []
    shape = piece.shape
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 1:
                positions.append((piece.x + x, piece.y + y))
    return positions

def valid_space(piece, grid):
    accepted_positions = [(x, y) for y in range(ROWS) for x in range(COLS) if grid[y][x] == BLACK]
    formatted = convert_shape_format(piece)
    for pos in formatted:
        if pos not in accepted_positions:
            if pos[1] >= 0:
                return False
    return True

def check_lost(positions):
    for _, y in positions:
        if y < 1:
            return True
    return False

def get_shape():
    return Piece(5, 0, random.randint(0, len(SHAPES) - 1))

def draw_text_middle(text, size, color, surface):
    font = pygame.font.SysFont("comicsans", size, bold=True)
    label = font.render(text, 1, color)
    surface.blit(label, (TOP_LEFT_X + WIDTH // 2 - label.get_width() // 2,
                         TOP_LEFT_Y + HEIGHT // 2 - label.get_height() // 2))

def draw_grid(surface, grid):
    for y in range(ROWS + 1):
        pygame.draw.line(surface, GRAY,
                         (TOP_LEFT_X, TOP_LEFT_Y + y * BLOCK_SIZE),
                         (TOP_LEFT_X + WIDTH, TOP_LEFT_Y + y * BLOCK_SIZE))
    for x in range(COLS + 1):
        pygame.draw.line(surface, GRAY,
                         (TOP_LEFT_X + x * BLOCK_SIZE, TOP_LEFT_Y),
                         (TOP_LEFT_X + x * BLOCK_SIZE, TOP_LEFT_Y + HEIGHT))

def clear_rows(grid, locked):
    inc = 0
    for y in range(ROWS - 1, -1, -1):
        row = grid[y]
        if BLACK not in row:
            inc += 1
            ind = y
            for x in range(COLS):
                try:
                    del locked[(x, y)]
                except:
                    continue
    if inc > 0:
        for key in sorted(list(locked), key=lambda x: x[1])[::-1]:
            x, y = key
            if y < ind:
                newKey = (x, y + inc)
                locked[newKey] = locked.pop(key)
    return inc

def draw_next_shape(piece, surface):
    font = pygame.font.SysFont('comicsans', 30)
    label = font.render('Next Shape', 1, (255, 255, 255))
    sx = TOP_LEFT_X + WIDTH + 50
    sy = TOP_LEFT_Y + HEIGHT // 2 - 50
    surface.blit(label, (sx + 10, sy - 30))
    shape = piece.shape
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 1:
                pygame.draw.rect(surface, piece.color,
                                 (sx + x * BLOCK_SIZE, sy + y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 0)

def draw_window(surface, grid, piece=None, next_piece=None):
    surface.fill(BLACK)

    # タイトル
    font = pygame.font.SysFont('comicsans', 60)
    label = font.render('TETRIS', 1, (255, 255, 255))
    surface.blit(label, (TOP_LEFT_X + WIDTH // 2 - label.get_width() // 2, 20))

    # ゲーム領域
    for y in range(ROWS):
        for x in range(COLS):
            pygame.draw.rect(surface, grid[y][x],
                             (TOP_LEFT_X + x * BLOCK_SIZE, TOP_LEFT_Y + y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE),
0)

    # 現在のブロック描画
    if piece:
        shape = piece.shape
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell == 1:
                    pygame.draw.rect(surface, piece.color,
                                     (TOP_LEFT_X + (piece.x + x) * BLOCK_SIZE,
                                      TOP_LEFT_Y + (piece.y + y) * BLOCK_SIZE,
                                      BLOCK_SIZE, BLOCK_SIZE), 0)

    draw_grid(surface, grid)

    # 次のブロック表示
    if next_piece:
        draw_next_shape(next_piece, surface)

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH + 200, HEIGHT))
    pygame.display.set_caption('テトリス')
    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.5  # 秒
    level_time = 0
    score = 0

    locked_positions = {}
    grid = create_grid(locked_positions)

    current_piece = get_shape()
    next_piece = get_shape()

    run = True
    while run:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        level_time += clock.get_rawtime()
        clock.tick()

        if level_time / 1000 > 5:
            level_time = 0
            if fall_speed > 0.12:
                fall_speed -= 0.01

        if fall_time / 1000 > fall_speed:
            fall_time = 0
            current_piece.y += 1
            if not valid_space(current_piece, grid) and current_piece.y > 0:
                current_piece.y -= 1
                for pos in convert_shape_format(current_piece):
                    locked_positions[pos] = current_piece.color
                current_piece = next_piece
                next_piece = get_shape()
                if check_lost(locked_positions):
                    run = False
                    draw_text_middle("GAME OVER", 40, (255, 255, 255), win)
                    pygame.display.update()
                    pygame.time.delay(2000)
                    break

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_piece.x -= 1
                    if not valid_space(current_piece, grid):
                        current_piece.x += 1
                elif event.key == pygame.K_RIGHT:
                    current_piece.x += 1
                    if not valid_space(current_piece, grid):
                        current_piece.x -= 1
                elif event.key == pygame.K_DOWN:
                    current_piece.y += 1
                    if not valid_space(current_piece, grid):
                        current_piece.y -= 1
                elif event.key == pygame.K_UP:
                    # 回転処理
                    current_piece.rotation += 1
                    original_shape = current_piece.shape
                    current_piece.shape = [list(row) for row in zip(*current_piece.shape[::-1])]
                    if not valid_space(current_piece, grid):
                        current_piece.rotation -= 1
                        current_piece.shape = original_shape

        add_score = clear_rows(grid, locked_positions)
        if add_score:
            score += add_score * 100

        draw_window(win, grid, current_piece, next_piece)
        pygame.display.update()

    pygame.quit()

if __name__ == '__main__':
    main()