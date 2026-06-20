import pygame
import random

# Configuration and Constants
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 600
GRID_SIZE = 30
COLS = 10
ROWS = 20
GAME_WIDTH = COLS * GRID_SIZE
GAME_HEIGHT = ROWS * GRID_SIZE

# Colors (Modern Palette)
COLOR_BG = (20, 20, 30)
COLOR_GRID = (40, 40, 50)
COLOR_TEXT = (240, 240, 240)
COLOR_UI_BG = (30, 30, 40)

# Tetromino Colors
COLORS = [
    (0, 255, 255),   # Cyan (I)
    (255, 255, 0),   # Yellow (O)
    (128, 0, 128),   # Purple (T)
    (0, 255, 0),     # Green (S)
    (255, 0, 0),     # Red (Z)
    (0, 0, 255),     # Blue (J)
    (255, 165, 0),   # Orange (L)
]

# Tetromino Shapes
SHAPES = [
    [[1, 1, 1, 1]], # I
    [[1, 1], [1, 1]], # O
    [[0, 1, 0], [1, 1, 1]], # T
    [[0, 1, 1], [1, 1, 0]], # S
    [[1, 1, 0], [0, 1, 1]], # Z
    [[1, 0, 0], [1, 1, 1]], # J
    [[0, 0, 1], [1, 1, 1]]  # L
]

class Piece:
    def __init__(self, x, y, shape_idx):
        self.x = x
        self.y = y
        self.shape_idx = shape_idx
        # Create a deep copy of the shape list
        self.shape = [list(row) for row in SHAPES[shape_idx]]
        self.color = COLORS[shape_idx]

    def rotate(self):
        # Rotate matrix 90 degrees clockwise
        self.shape = [list(row) for row in zip(*self.shape[::-1])]

class Tetris:
    def __init__(self):
        self.reset()

    def reset(self):
        self.grid = [[(0, 0, 0) for _ in range(COLS)] for _ in range(ROWS)]
        self.current_piece = self._new_piece()
        self.next_piece = self._new_piece()
        self.score = 0
        self.game_over = False

    def _new_piece(self):
        idx = random.randint(0, len(SHAPES) - 1)
        return Piece(COLS // 2 - 1, 0, idx)

    def check_collision(self, piece, dx=0, dy=0, shape=None):
        test_shape = shape if shape is not None else piece.shape
        for r, row in enumerate(test_shape):
            for c, val in enumerate(row):
                if val:
                    new_x = piece.x + c + dx
                    new_y = piece.y + r + dy
                    if (new_x < 0 or new_x >= COLS or 
                        new_y >= ROWS or 
                        (new_y >= 0 and self.grid[new_y][new_x] != (0, 0, 0))):
                        return True
        return False

    def lock_piece(self):
        for r, row in enumerate(self.current_piece.shape):
            for c, val in enumerate(row):
                if val:
                    py = self.current_piece.y + r
                    px = self.current_piece.x + c
                    if 0 <= py < ROWS and 0 <= px < COLS:
                        self.grid[py][px] = self.current_piece.color
        self.clear_lines()
        self.current_piece = self.next_piece
        self.next_piece = self._new_piece()
        if self.check_collision(self.current_piece):
            self.game_over = True

    def clear_lines(self):
        lines_to_clear = []
        for r in range(ROWS):
            if all(self.grid[r][c] != (0, 0, 0) for c in range(COLS)):
                lines_to_clear.append(r)
        
        for r in lines_to_clear:
            del self.grid[r]
            self.grid.insert(0, [(0, 0, 0) for _ in range(COLS)])
            self.score += 100 * len(lines_to_clear)

    def move(self, dx, dy):
        if not self.check_collision(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        elif dy > 0:
            self.lock_piece()
        return False

    def rotate_piece(self):
        new_shape = [list(row) for row in zip(*self.current_piece.shape[::-1])]
        if not self.check_collision(self.current_piece, shape=new_shape):
            self.current_piece.shape = new_shape

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Modern Tetris")
    clock = pygame.time.Clock()
    font_main = pygame.font.SysFont('Arial', 28, bold=True)
    font_ui = pygame.font.SysFont('Arial', 20, bold=True)

    game = Tetris()
    fall_time = 0
    fall_speed = 500 # ms

    running = True
    while running:
        screen.fill(COLOR_BG)
        fall_time += clock.get_rawtime()
        clock.tick()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game.game_over:
                    game.reset()
                    fall_speed = 500
                else:
                    if event.key == pygame.K_LEFT:
                        game.move(-1, 0)
                    if event.key == pygame.K_RIGHT:
                        game.move(1, 0)
                    if event.key == pygame.K_DOWN:
                        game.move(0, 1)
                    if event.key == pygame.K_UP:
                        game.rotate_piece()
                    if event.key == pygame.K_SPACE:
                        while game.move(0, 1): pass

        # Gravity logic
        if not game.game_over:
            if fall_time >= fall_speed:
                game.move(0, 1)
                fall_time = 0

        # --- Rendering ---
        
        # 1. Draw Grid (The playing area)
        grid_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
        grid_surface.fill((30, 30, 40))
        for r in range(ROWS):
            for c in range(COLS):
                rect = pygame.Rect(c * GRID_SIZE, r * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                color = game.grid[r][c]
                pygame.draw.rect(grid_surface, color, rect)
                if color == (0, 0, 0):
                    pygame.draw.rect(grid_surface, COLOR_GRID, rect, 1)
        screen.blit(grid_surface, (0, 0))

        # 2. Draw Current Piece
        if not game.game_over:
            for r, row in enumerate(game.current_piece.shape):
                for c, val in enumerate(row):
                    if val:
                        px = (game.current_piece.x + c) * GRID_SIZE
                        py = (game.current_piece.y + r) * GRID_SIZE
                        rect = pygame.Rect(px, py, GRID_SIZE - 1, GRID_SIZE - 1)
                        pygame.draw.rect(screen, game.current_piece.color, rect)

        # 3. Draw UI (Right Panel)
        ui_x = GAME_WIDTH + 30
        
        # Score
        score_label = font_main.render("SCORE", True, COLOR_TEXT)
        screen.blit(score_label, (ui_x, 20))
        score_val = font_main.render(str(game.score), True, (255, 255, 255))
        screen.blit(score_val, (ui_x, 50))

        # Next Piece Preview
        next_label = font_main.render("NEXT", True, COLOR_TEXT)
        screen.blit(next_label, (ui_x, 150))
        
        preview_surface = pygame.Surface((COLS * GRID_SIZE, ROWS * GRID_SIZE))
        preview_surface.fill(COLOR_UI_BG)
        for r, row in enumerate(game.next_piece.shape):
            for c, val in enumerate(row):
                if val:
                    rect = pygame.Rect(c * GRID_SIZE, r * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                    pygame.draw.rect(preview_surface, game.next_piece.color, rect)
        screen.blit(preview_surface, (ui_x, 190))

        # Game Over Overlay
        if game.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            over_text = font_main.render("GAME OVER", True, (255, 50, 50))
            retry_text = font_ui.render("Press any key to retry", True, COLOR_TEXT)
            screen.blit(over_text, (SCREEN_WIDTH // 2 - over_text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
            screen.blit(retry_text, (SCREEN_WIDTH // 2 - retry_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
