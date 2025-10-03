import pygame
import random
import math
import json
import os
from enum import Enum
from typing import List, Tuple

# Initialize pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
GRID_SIZE = 20
GRID_WIDTH = 35  # Fixed grid width for better play area
GRID_HEIGHT = 25  # Fixed grid height for better play area

# Colors - HMPTI Blue Theme
DARK_BLUE = (20, 40, 80)      # Dark blue background
LIGHT_BLUE = (40, 80, 160)    # Light blue accents
NEON_BLUE = (20, 150, 255)    # Bright blue for snake
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
PURPLE = (138, 43, 226)
BLUE = (30, 144, 255)
ORANGE = (255, 165, 0)
GRID_COLOR = (100, 150, 200)  # Visible grid color

class GameState(Enum):
    MENU = 1
    NAME_INPUT = 2
    PLAYING = 3
    PAUSED = 4
    GAME_OVER = 5
    LEADERBOARD = 6

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class Button:
    def __init__(self, x, y, width, height, text, font, color=NEON_BLUE, hover_color=LIGHT_BLUE, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.is_clicked = False
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_clicked = True
                return True
        return False
    
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, screen):
        # Button background
        current_color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)
        
        # Button text
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
        # Glow effect when hovered
        if self.is_hovered:
            glow_rect = pygame.Rect(self.rect.x - 2, self.rect.y - 2, self.rect.width + 4, self.rect.height + 4)
            pygame.draw.rect(screen, (255, 255, 255, 100), glow_rect, 2, border_radius=12)

class Particle:
    def __init__(self, x, y, color, size=3):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.color = color
        self.size = size
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.05)
        self.rect = pygame.Rect(x - size, y - size, size * 2, size * 2)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1  # gravity
        self.life -= self.decay
        self.size = max(1, self.size * 0.99)
        self.rect.center = (int(self.x), int(self.y))
        return self.life > 0
    
    def draw(self, screen):
        if self.life > 0:
            alpha = max(50, int(255 * self.life))
            # Use simple circles for better performance
            color = (*self.color[:3], alpha)
            # Draw directly without creating new surface
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), max(1, int(self.size)))

class Snake:
    def __init__(self):
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT  # Buffer for next direction
        self.grow_pending = 0
        self.color_intensity = 1.0
        self.direction_changed_this_frame = False
        
    def move(self):
        # Apply buffered direction change
        self.direction = self.next_direction
        self.direction_changed_this_frame = False  # Reset the flag
        
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        # Check wall collision
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or 
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            return False
        
        # Check self collision
        if new_head in self.body:
            return False
        
        self.body.insert(0, new_head)
        
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()
        
        return True
    
    def grow(self, amount=1):
        self.grow_pending += amount
    
    def change_direction(self, new_direction):
        # Prevent multiple direction changes in one frame
        if self.direction_changed_this_frame:
            return
        
        # Prevent reversing into self - check against current direction, not buffered direction
        current_dx, current_dy = self.direction.value
        new_dx, new_dy = new_direction.value
        
        # Don't allow opposite direction (reversing into self)
        if (current_dx, current_dy) != (-new_dx, -new_dy):
            self.next_direction = new_direction
            self.direction_changed_this_frame = True
    
    def draw(self, screen, offset_x, offset_y):
        for i, (x, y) in enumerate(self.body):
            rect = pygame.Rect(
                offset_x + x * GRID_SIZE + 1,
                offset_y + y * GRID_SIZE + 1,
                GRID_SIZE - 2,
                GRID_SIZE - 2
            )
            
            # Head is brighter
            if i == 0:
                color = NEON_BLUE  # Changed to blue theme
                # Simplified glow effect for better performance
                glow_rect = pygame.Rect(rect.x - 1, rect.y - 1, rect.width + 2, rect.height + 2)
                pygame.draw.rect(screen, (100, 200, 255), glow_rect, border_radius=6)
                pygame.draw.rect(screen, color, rect, border_radius=4)
                # Eyes - smaller for better performance
                eye_size = 3
                eye1_pos = (rect.x + 5, rect.y + 5)
                eye2_pos = (rect.x + rect.width - 8, rect.y + 5)
                pygame.draw.circle(screen, WHITE, eye1_pos, eye_size)
                pygame.draw.circle(screen, WHITE, eye2_pos, eye_size)
            else:
                # Body segments fade with blue theme
                intensity = max(0.3, 1.0 - (i * 0.05))
                color = (
                    int(LIGHT_BLUE[0] * intensity),
                    int(LIGHT_BLUE[1] * intensity),
                    int(LIGHT_BLUE[2] * intensity)
                )
                pygame.draw.rect(screen, color, rect, border_radius=4)

class Food:
    def __init__(self, snake_body=None):
        self.position = (0, 0)
        self.type = "normal"  # normal, bonus, speed
        self.animation_time = 0
        self.spawn_new(snake_body)
    
    def spawn_new(self, snake_body=None):
        # Try to spawn food in a valid position (not on snake)
        max_attempts = 100
        attempts = 0
        
        while attempts < max_attempts:
            self.position = (
                random.randint(0, GRID_WIDTH - 1),
                random.randint(0, GRID_HEIGHT - 1)
            )
            
            # Check if position is valid (not overlapping with snake)
            if snake_body is None or self.position not in snake_body:
                break
            attempts += 1
        
        # 10% chance for special food
        if random.random() < 0.1:
            self.type = random.choice(["bonus", "speed"])
        else:
            self.type = "normal"
        
        self.animation_time = 0
    
    def update(self, dt):
        self.animation_time += dt
    
    def draw(self, screen, offset_x, offset_y):
        x, y = self.position
        center_x = offset_x + x * GRID_SIZE + GRID_SIZE // 2
        center_y = offset_y + y * GRID_SIZE + GRID_SIZE // 2
        
        # Pulsing animation
        pulse = 1 + 0.2 * math.sin(self.animation_time * 5)
        radius = int((GRID_SIZE // 2 - 2) * pulse)
        
        if self.type == "normal":
            color = RED
        elif self.type == "bonus":
            color = GOLD
        else:  # speed
            color = BLUE
        
        # Optimized glow effect - draw multiple circles instead of creating surface
        glow_radius = radius + 3
        glow_color = (*color, 30)
        for i in range(3):
            glow_r = glow_radius - i
            if glow_r > 0:
                pygame.draw.circle(screen, color, (center_x, center_y), glow_r, 1)
        
        # Main food
        pygame.draw.circle(screen, color, (center_x, center_y), radius)
        
        # Highlight
        highlight_pos = (center_x - radius // 3, center_y - radius // 3)
        pygame.draw.circle(screen, WHITE, highlight_pos, max(1, radius // 3))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🐍 S1 HMPTI UKSW - Snake Game")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.state = GameState.MENU
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.high_score = self.load_high_score()
        self.speed = 8  # moves per second
        self.particles = []
        
        # Player name and leaderboard
        self.player_name = ""
        self.input_active = False
        self.leaderboard = self.load_leaderboard()
        self.leaderboard_result = None  # Store result of leaderboard addition
        
        # Timing
        self.last_move_time = 0
        self.move_delay = 1000 / self.speed  # milliseconds
        self.last_input_time = 0  # Add input timing to prevent spam
        
        # Fonts
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # Animation
        self.menu_animation = 0
        
        # Performance optimizations
        self._background_surface: pygame.Surface = pygame.Surface((1, 1))  # Initialize
        self._cached_surfaces = {}
        self._grid_surface: pygame.Surface = pygame.Surface((1, 1))  # Initialize
        self._last_particle_cleanup = 0
        self._ui_cache = {}
        self._last_score = -1  # Cache UI when score doesn't change
        
        # Initialize buttons
        self.init_buttons()
        
        self.create_cached_surfaces()
    
    def init_buttons(self):
        """Initialize all menu buttons"""
        button_width = 200
        button_height = 50
        button_spacing = 20
        start_y = 280
        center_x = WINDOW_WIDTH // 2 - button_width // 2
        
        # Main menu buttons
        self.menu_buttons = {
            'start': Button(center_x, start_y, button_width, button_height, "Start Game", self.font_medium),
            'leaderboard': Button(center_x, start_y + button_height + button_spacing, button_width, button_height, "Leaderboard", self.font_medium),
            'quit': Button(center_x, start_y + 2 * (button_height + button_spacing), button_width, button_height, "Quit", self.font_medium, color=RED, hover_color=(255, 100, 100))
        }
        
        # Name input buttons
        self.name_input_buttons = {
            'confirm': Button(center_x, WINDOW_HEIGHT // 2 + 80, button_width, button_height, "Confirm", self.font_medium),
            'back': Button(center_x, WINDOW_HEIGHT // 2 + 80 + button_height + button_spacing, button_width, button_height, "Back", self.font_medium, color=RED, hover_color=(255, 100, 100))
        }
        
        # Leaderboard buttons
        self.leaderboard_buttons = {
            'back': Button(center_x, WINDOW_HEIGHT - 100, button_width, button_height, "Back to Menu", self.font_medium)
        }
        
        # Game over buttons
        self.game_over_buttons = {
            'restart': Button(center_x - 110, WINDOW_HEIGHT // 2 + 120, 100, 40, "Restart", self.font_small),
            'leaderboard': Button(center_x - 5, WINDOW_HEIGHT // 2 + 120, 110, 40, "Leaderboard", self.font_small),
            'menu': Button(center_x + 110, WINDOW_HEIGHT // 2 + 120, 100, 40, "Menu", self.font_small, color=RED, hover_color=(255, 100, 100))
        }
        
        # Pause buttons
        self.pause_buttons = {
            'resume': Button(center_x, WINDOW_HEIGHT // 2 + 80, button_width, button_height, "Resume", self.font_medium),
            'restart': Button(center_x, WINDOW_HEIGHT // 2 + 80 + button_height + button_spacing, button_width, button_height, "Restart", self.font_medium),
            'menu': Button(center_x, WINDOW_HEIGHT // 2 + 80 + 2 * (button_height + button_spacing), button_width, button_height, "Menu", self.font_medium, color=RED, hover_color=(255, 100, 100))
        }
    
    def create_cached_surfaces(self):
        """Pre-create surfaces for better performance"""
        # Cache gradient background with blue theme
        self._background_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        for y in range(WINDOW_HEIGHT):
            ratio = y / WINDOW_HEIGHT
            r = int(DARK_BLUE[0] * (1 - ratio) + BLACK[0] * ratio)
            g = int(DARK_BLUE[1] * (1 - ratio) + BLACK[1] * ratio)
            b = int(DARK_BLUE[2] * (1 - ratio) + BLACK[2] * ratio)
            pygame.draw.line(self._background_surface, (r, g, b), (0, y), (WINDOW_WIDTH, y))
        
        # Cache grid surface with visible lines
        self._grid_surface = pygame.Surface((GRID_WIDTH * GRID_SIZE, GRID_HEIGHT * GRID_SIZE), pygame.SRCALPHA)
        for x in range(0, GRID_WIDTH + 1):
            start_pos = (x * GRID_SIZE, 0)
            end_pos = (x * GRID_SIZE, GRID_HEIGHT * GRID_SIZE)
            pygame.draw.line(self._grid_surface, GRID_COLOR, start_pos, end_pos, 1)
        for y in range(0, GRID_HEIGHT + 1):
            start_pos = (0, y * GRID_SIZE)
            end_pos = (GRID_WIDTH * GRID_SIZE, y * GRID_SIZE)
            pygame.draw.line(self._grid_surface, GRID_COLOR, start_pos, end_pos, 1)
        
    def load_high_score(self):
        try:
            if os.path.exists("high_score.json"):
                with open("high_score.json", "r") as f:
                    return json.load(f).get("high_score", 0)
        except:
            pass
        return 0
    
    def save_high_score(self):
        try:
            with open("high_score.json", "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except:
            pass
    
    def load_leaderboard(self):
        try:
            if os.path.exists("leaderboard.json"):
                with open("leaderboard.json", "r") as f:
                    return json.load(f).get("scores", [])
        except:
            pass
        return []
    
    def save_leaderboard(self):
        try:
            with open("leaderboard.json", "w") as f:
                json.dump({"scores": self.leaderboard}, f)
        except:
            pass
    
    def add_to_leaderboard(self, name, score):
        # Check if name already exists in leaderboard
        existing_entry = None
        for i, entry in enumerate(self.leaderboard):
            if entry["name"].lower() == name.lower():  # Case-insensitive comparison
                existing_entry = i
                break
        
        result = {"type": "new", "message": ""}
        
        if existing_entry is not None:
            # Update existing entry only if new score is higher
            old_score = self.leaderboard[existing_entry]["score"]
            if score > old_score:
                self.leaderboard[existing_entry]["score"] = score
                result = {"type": "updated", "message": f"Score updated! {old_score} → {score}"}
            else:
                result = {"type": "lower", "message": f"Previous best: {old_score}"}
        else:
            # Add new entry
            self.leaderboard.append({"name": name, "score": score})
            result = {"type": "new", "message": "Added to leaderboard!"}
        
        # Sort and keep top 10
        self.leaderboard.sort(key=lambda x: x["score"], reverse=True)
        self.leaderboard = self.leaderboard[:10]  # Keep top 10
        self.save_leaderboard()
        
        return result
    
    def add_particles(self, x, y, color, count=10):
        # Limit particle count for performance
        if len(self.particles) > 30:  # Reduced from default
            count = min(count, 5)  # Reduce particles when many exist
        
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
    
    def update_particles(self):
        # Optimize particle updates
        current_time = pygame.time.get_ticks()
        
        # Update particles in-place for better performance
        alive_particles = []
        for particle in self.particles:
            if particle.update():
                alive_particles.append(particle)
        self.particles = alive_particles
        
        # Limit particle count for performance
        if len(self.particles) > 50:
            self.particles = self.particles[-50:]
        
        # Periodic cleanup to prevent memory issues
        if current_time - self._last_particle_cleanup > 5000:  # Every 5 seconds
            self.particles = [p for p in self.particles if p.life > 0.1]
            self._last_particle_cleanup = current_time
    
    def draw_gradient_background(self):
        # Use cached background surface for much better performance
        self.screen.blit(self._background_surface, (0, 0))
    
    def draw_grid(self, offset_x, offset_y):
        # Use cached grid surface for better performance
        self.screen.blit(self._grid_surface, (offset_x, offset_y))
    
    def draw_ui(self):
        # University header during gameplay
        header_text = "S1 HMPTI UKSW - Snake Game"
        header_surface = self.font_small.render(header_text, True, GOLD)
        header_rect = header_surface.get_rect(center=(WINDOW_WIDTH // 2, 20))
        
        # Header background for better visibility
        header_bg = pygame.Rect(header_rect.x - 10, header_rect.y - 5, header_rect.width + 20, header_rect.height + 10)
        pygame.draw.rect(self.screen, (0, 0, 0, 150), header_bg, border_radius=5)
        pygame.draw.rect(self.screen, GOLD, header_bg, 1, border_radius=5)
        
        self.screen.blit(header_surface, header_rect)
        
        # Score panel
        panel_rect = pygame.Rect(WINDOW_WIDTH - 180, 50, 160, 200)  # Moved down to make room for header
        pygame.draw.rect(self.screen, (20, 20, 40, 200), panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, NEON_BLUE, panel_rect, 2, border_radius=10)
        
        # Score text
        score_text = self.font_medium.render("SCORE", True, WHITE)
        score_value = self.font_large.render(str(self.score), True, NEON_BLUE)
        high_score_text = self.font_small.render("HIGH SCORE", True, WHITE)
        high_score_value = self.font_medium.render(str(self.high_score), True, GOLD)
        
        self.screen.blit(score_text, (panel_rect.x + 10, panel_rect.y + 10))
        self.screen.blit(score_value, (panel_rect.x + 10, panel_rect.y + 45))
        self.screen.blit(high_score_text, (panel_rect.x + 10, panel_rect.y + 100))
        self.screen.blit(high_score_value, (panel_rect.x + 10, panel_rect.y + 125))
        
        # Speed indicator
        speed_text = self.font_small.render(f"Speed: {self.speed}", True, WHITE)
        self.screen.blit(speed_text, (panel_rect.x + 10, panel_rect.y + 170))
        
        # Player name
        if self.player_name:
            player_text = self.font_small.render(f"Player: {self.player_name[:10]}", True, LIGHT_BLUE)
            self.screen.blit(player_text, (panel_rect.x + 10, panel_rect.y + 190))
        
        # Instructions
        if self.state == GameState.PLAYING:
            instructions = [
                "WASD/Arrows: Move",
                "P: Pause",
                "R: Restart"
            ]
            for i, instruction in enumerate(instructions):
                text = self.font_small.render(instruction, True, WHITE)
                self.screen.blit(text, (20, WINDOW_HEIGHT - 80 + i * 25))
    
    def draw_menu(self):
        self.menu_animation += 0.1
        
        # University title
        university_title = "S1 HMPTI UKSW"
        university_surface = self.font_medium.render(university_title, True, GOLD)
        university_rect = university_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        
        # Glow effect for university title
        university_glow = self.font_medium.render(university_title, True, (255, 215, 0, 100))
        for offset in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            glow_rect = university_rect.copy()
            glow_rect.x += offset[0]
            glow_rect.y += offset[1]
            self.screen.blit(university_glow, glow_rect)
        
        self.screen.blit(university_surface, university_rect)
        
        # Title with glow
        title_text = "🐍 SNAKE GAME"
        title_surface = self.font_large.render(title_text, True, NEON_BLUE)  # Changed to blue
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        
        # Glow effect
        glow_surface = self.font_large.render(title_text, True, (20, 150, 255, 100))
        for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            glow_rect = title_rect.copy()
            glow_rect.x += offset[0]
            glow_rect.y += offset[1]
            self.screen.blit(glow_surface, glow_rect)
        
        self.screen.blit(title_surface, title_rect)
        
        # Draw menu buttons
        mouse_pos = pygame.mouse.get_pos()
        for button in self.menu_buttons.values():
            button.update(mouse_pos)
            button.draw(self.screen)
        
        # High score display
        if self.high_score > 0:
            high_score_text = f"High Score: {self.high_score}"
            high_score_surface = self.font_small.render(high_score_text, True, GOLD)
            high_score_rect = high_score_surface.get_rect(center=(WINDOW_WIDTH // 2, 480))
            self.screen.blit(high_score_surface, high_score_rect)
    
    def draw_name_input(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Name input title
        title_text = "Enter Your Name"
        title_surface = self.font_large.render(title_text, True, NEON_BLUE)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 100))
        self.screen.blit(title_surface, title_rect)
        
        # Input box
        input_box = pygame.Rect(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 20, 300, 40)
        pygame.draw.rect(self.screen, WHITE, input_box)
        pygame.draw.rect(self.screen, NEON_BLUE, input_box, 2)
        
        # Player name text
        name_surface = self.font_medium.render(self.player_name, True, BLACK)
        name_rect = name_surface.get_rect(center=input_box.center)
        self.screen.blit(name_surface, name_rect)
        
        # Cursor
        if self.input_active:
            cursor_x = name_rect.right + 2
            cursor_y = input_box.y + 5
            pygame.draw.line(self.screen, BLACK, (cursor_x, cursor_y), (cursor_x, cursor_y + 30), 2)
        
        # Instructions
        instruction_text = "Type your name (max 15 characters)"
        instruction_surface = self.font_small.render(instruction_text, True, WHITE)
        instruction_rect = instruction_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))
        self.screen.blit(instruction_surface, instruction_rect)
        
        # Draw name input buttons
        mouse_pos = pygame.mouse.get_pos()
        for button in self.name_input_buttons.values():
            button.update(mouse_pos)
            button.draw(self.screen)
    
    def draw_leaderboard(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Leaderboard title
        title_text = "🏆 LEADERBOARD"
        title_surface = self.font_large.render(title_text, True, GOLD)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_surface, title_rect)
        
        # Leaderboard entries
        if self.leaderboard:
            for i, entry in enumerate(self.leaderboard[:10]):
                y_pos = 160 + i * 35
                rank_text = f"{i+1}."
                name_text = entry["name"]
                score_text = str(entry["score"])
                
                # Rank
                rank_surface = self.font_medium.render(rank_text, True, WHITE)
                self.screen.blit(rank_surface, (WINDOW_WIDTH // 2 - 150, y_pos))
                
                # Name
                name_surface = self.font_medium.render(name_text, True, NEON_BLUE)
                self.screen.blit(name_surface, (WINDOW_WIDTH // 2 - 120, y_pos))
                
                # Score
                score_surface = self.font_medium.render(score_text, True, GOLD)
                score_rect = score_surface.get_rect()
                self.screen.blit(score_surface, (WINDOW_WIDTH // 2 + 100, y_pos))
        else:
            no_scores_text = "No scores yet!"
            no_scores_surface = self.font_medium.render(no_scores_text, True, WHITE)
            no_scores_rect = no_scores_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
            self.screen.blit(no_scores_surface, no_scores_rect)
        
        # Back instruction
        mouse_pos = pygame.mouse.get_pos()
        for button in self.leaderboard_buttons.values():
            button.update(mouse_pos)
            button.draw(self.screen)
    
    def draw_pause_screen(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        # Draw pause buttons
        mouse_pos = pygame.mouse.get_pos()
        for button in self.pause_buttons.values():
            button.update(mouse_pos)
            button.draw(self.screen)
    
    def draw_game_over(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over text
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 60))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = f"Final Score: {self.score}"
        score_surface = self.font_medium.render(score_text, True, WHITE)
        score_rect = score_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(score_surface, score_rect)
        
        # New high score
        if self.score == self.high_score and self.score > 0:
            new_high_text = "NEW HIGH SCORE!"
            new_high_surface = self.font_medium.render(new_high_text, True, GOLD)
            new_high_rect = new_high_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 40))
            self.screen.blit(new_high_surface, new_high_rect)
        
        # Leaderboard feedback
        if self.leaderboard_result:
            y_offset = 80 if self.score == self.high_score and self.score > 0 else 60
            
            if self.leaderboard_result["type"] == "updated":
                feedback_color = GOLD
            elif self.leaderboard_result["type"] == "new":
                feedback_color = NEON_BLUE
            else:  # lower score
                feedback_color = WHITE
            
            feedback_surface = self.font_small.render(self.leaderboard_result["message"], True, feedback_color)
            feedback_rect = feedback_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + y_offset))
            self.screen.blit(feedback_surface, feedback_rect)
        
        # Draw game over buttons
        mouse_pos = pygame.mouse.get_pos()
        for button in self.game_over_buttons.values():
            button.update(mouse_pos)
            button.draw(self.screen)
    
    def reset_game(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.speed = 8
        self.particles = []
        self.move_delay = 1000 / self.speed
        self.leaderboard_result = None  # Reset leaderboard feedback
        self.state = GameState.PLAYING
    
    def handle_food_collision(self):
        if self.snake.body[0] == self.food.position:
            # Add particles with performance consideration - updated for new offset
            food_x = 100 + self.food.position[0] * GRID_SIZE + GRID_SIZE // 2
            food_y = 70 + self.food.position[1] * GRID_SIZE + GRID_SIZE // 2  # Updated from 50 to 70
            
            if self.food.type == "normal":
                self.score += 10
                self.snake.grow(1)
                self.add_particles(food_x, food_y, RED, 8)  # Reduced particles
            elif self.food.type == "bonus":
                self.score += 50
                self.snake.grow(2)
                self.add_particles(food_x, food_y, GOLD, 12)  # Reduced particles
            elif self.food.type == "speed":
                self.score += 25
                self.snake.grow(1)
                self.speed = min(15, self.speed + 1)
                self.move_delay = 1000 / self.speed
                self.add_particles(food_x, food_y, BLUE, 15)  # Reduced particles
            
            # Update high score
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            
            self.food.spawn_new(self.snake.body)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            # Handle button clicks for all states
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == GameState.MENU:
                    if self.menu_buttons['start'].handle_event(event):
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif self.menu_buttons['leaderboard'].handle_event(event):
                        self.state = GameState.LEADERBOARD
                    elif self.menu_buttons['quit'].handle_event(event):
                        return False
                
                elif self.state == GameState.NAME_INPUT:
                    if self.name_input_buttons['confirm'].handle_event(event):
                        if self.player_name.strip():
                            self.reset_game()
                        else:
                            self.player_name = "Anonymous"
                            self.reset_game()
                    elif self.name_input_buttons['back'].handle_event(event):
                        self.state = GameState.MENU
                
                elif self.state == GameState.LEADERBOARD:
                    if self.leaderboard_buttons['back'].handle_event(event):
                        self.state = GameState.MENU
                
                elif self.state == GameState.PAUSED:
                    if self.pause_buttons['resume'].handle_event(event):
                        self.state = GameState.PLAYING
                    elif self.pause_buttons['restart'].handle_event(event):
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif self.pause_buttons['menu'].handle_event(event):
                        self.state = GameState.MENU
                
                elif self.state == GameState.GAME_OVER:
                    if self.game_over_buttons['restart'].handle_event(event):
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif self.game_over_buttons['leaderboard'].handle_event(event):
                        self.state = GameState.LEADERBOARD
                    elif self.game_over_buttons['menu'].handle_event(event):
                        self.state = GameState.MENU
            
            # Handle keyboard events
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.NAME_INPUT:
                    if event.key == pygame.K_RETURN:
                        if self.player_name.strip():
                            self.reset_game()
                        else:
                            self.player_name = "Anonymous"
                            self.reset_game()
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                    else:
                        # Add character to name
                        if len(self.player_name) < 15 and event.unicode.isprintable():
                            self.player_name += event.unicode
                
                elif self.state == GameState.PLAYING:
                    # Movement with input timing protection
                    current_time = pygame.time.get_ticks()
                    if current_time - self.last_input_time > 50:  # 50ms minimum between inputs
                        if event.key in [pygame.K_w, pygame.K_UP]:
                            self.snake.change_direction(Direction.UP)
                            self.last_input_time = current_time
                        elif event.key in [pygame.K_s, pygame.K_DOWN]:
                            self.snake.change_direction(Direction.DOWN)
                            self.last_input_time = current_time
                        elif event.key in [pygame.K_a, pygame.K_LEFT]:
                            self.snake.change_direction(Direction.LEFT)
                            self.last_input_time = current_time
                        elif event.key in [pygame.K_d, pygame.K_RIGHT]:
                            self.snake.change_direction(Direction.RIGHT)
                            self.last_input_time = current_time
                    
                    # Non-movement keys don't need timing protection
                    if event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_r:
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                # Legacy keyboard shortcuts (still available)
                elif self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif event.key == pygame.K_l:
                        self.state = GameState.LEADERBOARD
                    elif event.key == pygame.K_ESCAPE:
                        return False
                
                elif self.state == GameState.LEADERBOARD:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_r:
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.state = GameState.NAME_INPUT
                        self.input_active = True
                        self.player_name = ""
                    elif event.key == pygame.K_l:
                        self.state = GameState.LEADERBOARD
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
        
        return True
    
    def update(self, dt):
        current_time = pygame.time.get_ticks()
        
        if self.state == GameState.PLAYING:
            # Move snake
            if current_time - self.last_move_time >= self.move_delay:
                if not self.snake.move():
                    # Game over - add to leaderboard
                    if self.player_name and self.score > 0:
                        self.leaderboard_result = self.add_to_leaderboard(self.player_name, self.score)
                    else:
                        self.leaderboard_result = None
                    self.state = GameState.GAME_OVER
                else:
                    self.handle_food_collision()
                self.last_move_time = current_time
            
            # Update food animation
            self.food.update(dt)
        
        # Update particles
        self.update_particles()
    
    def draw(self):
        # Background
        self.draw_gradient_background()
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.NAME_INPUT:
            self.draw_name_input()
        elif self.state == GameState.LEADERBOARD:
            self.draw_leaderboard()
        else:
            # Game area - moved down to accommodate header
            game_offset_x = 100
            game_offset_y = 70  # Increased from 50 to make room for header
            
            # Draw grid
            self.draw_grid(game_offset_x, game_offset_y)
            
            # Draw game objects
            self.food.draw(self.screen, game_offset_x, game_offset_y)
            self.snake.draw(self.screen, game_offset_x, game_offset_y)
            
            # Draw UI
            self.draw_ui()
            
            # Draw particles in batches for better performance
            if self.particles:
                for particle in self.particles[-20:]:  # Limit visible particles
                    particle.draw(self.screen)
            
            # Overlays
            if self.state == GameState.PAUSED:
                self.draw_pause_screen()
            elif self.state == GameState.GAME_OVER:
                self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        
        while running:
            # Improved frame rate management
            dt = self.clock.tick(60) / 1000.0  # Cap at 60 FPS for smooth performance
            
            running = self.handle_events()
            self.update(dt)
            self.draw()
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()