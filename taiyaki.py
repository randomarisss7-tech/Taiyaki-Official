import pygame
import sys
import random

# --- 1. Game Constants ---
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 550
POND_Y_START = 100
POND_HEIGHT = 400
WIN_SCORE = 10
FPS = 30
FISH_CHANCE = 0.6

# Item Spawn Timing
MIN_SPAWN_TIME = 2000
MAX_SPAWN_TIME = 3000
ITEM_TIMEOUT = 1500

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
POND_BLUE = (0, 100, 150)
POND_BORDER = (0, 50, 75)
PLAYER1_COLOR = (50, 150, 255)
PLAYER2_COLOR = (255, 50, 50)
FISH_COLOR = (0, 200, 0)
BOMB_COLOR = (255, 165, 0)
SCORE_YELLOW = (255, 255, 100)
MESSAGE_GRAY = (180, 180, 180)
ORANGE = (255, 140, 0)
ORANGE_HOVER = (255, 165, 0)
ORANGE_TEXT = (255, 255, 255)

# Initialize global variables for popup
popup_text = ""
popup_start_time = 0

pygame.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Taiyaki")

# Load Images (Your original paths)
LEFT_PAW_IMG = pygame.image.load("left_paw1.png").convert_alpha()
RIGHT_PAW_IMG = pygame.image.load("right_paw1.png").convert_alpha()
BG = pygame.transform.scale(
    pygame.image.load("bg_image.png"), 
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

LEFT_PAW_IMG = pygame.transform.scale(LEFT_PAW_IMG, (500, 275))
RIGHT_PAW_IMG = pygame.transform.scale(RIGHT_PAW_IMG, (500, 275))
FISH_IMG = pygame.image.load("fish_image.png").convert_alpha()
BOMB_IMG = pygame.image.load("bomb_image.png").convert_alpha()

fish_width, fish_height = 150, 130
bomb_width, bomb_height = 150, 130

FISH_IMG = pygame.transform.scale(FISH_IMG, (fish_width, fish_height))
BOMB_IMG = pygame.transform.scale(BOMB_IMG, (bomb_width, bomb_height))

PAUSE_IMG = pygame.image.load("pause.png").convert_alpha()
HOME_IMG = pygame.image.load("home.png").convert_alpha()

PAUSE_IMG = pygame.transform.scale(PAUSE_IMG, (60, 30))
HOME_IMG = pygame.transform.scale(HOME_IMG, (60, 30))


class Button:
    def __init__(self, x, y, w, h, text, font, text_color, bg_color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = font.render(text, True, text_color)
        self.text_rect = self.text.get_rect(center=self.rect.center)
        self.bg_color = bg_color

    def draw(self, screen):
        pygame.draw.rect(screen, self.bg_color, self.rect, border_radius=12)
        screen.blit(self.text, self.text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)


def show_title_screen(screen):
    clock = pygame.time.Clock()

    title_bg = pygame.image.load("title_screen.png").convert_alpha()
    title_bg = pygame.transform.scale(title_bg, (screen.get_width(), screen.get_height()))

    button_width = 198
    button_height = 70

    button1_x = (screen.get_width() - button_width) // 6.4
    button1_y = screen.get_height() * 0.63
    button1_rect = pygame.Rect(button1_x, button1_y, button_width, button_height)

    button2_x = button1_x
    button2_y = button1_y + button_height + 25 
    button2_rect = pygame.Rect(button2_x, button2_y, button_width, button_height)

    font = pygame.font.Font(None, 53)
    start_text = font.render("PvP", True, (255, 255, 255))
    start_rect = start_text.get_rect(center=button1_rect.center)
    howto_text = font.render("PvC", True, (255, 255, 255))
    howto_rect = howto_text.get_rect(center=button2_rect.center)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if button1_rect.collidepoint(event.pos):
                    return "PvP" 
                if button2_rect.collidepoint(event.pos):
                    return "PvC" 
                
        screen.blit(title_bg, (0, 0))
        pygame.draw.rect(screen, (255, 128, 0), button1_rect, border_radius=20)
        pygame.draw.rect(screen, (0, 0, 0), button1_rect, 4, border_radius=20)
        screen.blit(start_text, start_rect)

        pygame.draw.rect(screen, (255, 128, 0), button2_rect, border_radius=20)
        pygame.draw.rect(screen, (0, 0, 0), button2_rect, 4, border_radius=20)
        screen.blit(howto_text, howto_rect)

        pygame.display.flip()
        clock.tick(60)


class Player:
    def __init__(self, name, color, control_key, side_x, paw_y):
        self.name = name
        self.score = 0
        self.color = color
        self.control_key = control_key
        self.side_x = side_x 
        self.paw_y = paw_y 

        self.paw_length = 0 
        self.max_paw_length = 100 
        self.paw_speed = 100
        self.is_pouncing = False
        self.last_item = None 

    def update_animation(self):
        if self.is_pouncing:
            self.paw_length += self.paw_speed
            if self.paw_length >= self.max_paw_length:
                self.paw_length = self.max_paw_length
                self.is_pouncing = False
        elif self.paw_length > 0:
            self.paw_length -= self.paw_speed
            if self.paw_length <= 0:
                self.paw_length = 0
                self.last_item = None

    def draw(self, screen):
        start_x = self.side_x
        if self.name.startswith("Player 1"):
            end_x = start_x + self.paw_length
        else:
            end_x = start_x - self.paw_length
        paw_x = end_x

        pygame.draw.line(screen, self.color, (start_x, self.paw_y), (paw_x, self.paw_y), 20)

        if self.name.startswith("Player 1"):
            screen.blit(LEFT_PAW_IMG, (paw_x - LEFT_PAW_IMG.get_width() // 2, self.paw_y - LEFT_PAW_IMG.get_height() // 2))
        else:
            screen.blit(RIGHT_PAW_IMG, (paw_x - RIGHT_PAW_IMG.get_width() // 2, self.paw_y - RIGHT_PAW_IMG.get_height() // 2))

        if self.paw_length == self.max_paw_length and self.last_item:
            outcome_color = FISH_COLOR if self.last_item == 'fish' else BOMB_COLOR
            pygame.draw.circle(screen, outcome_color, (int(paw_x), int(self.paw_y)), 10)


def draw_text(screen, text, font, color, x, y, align='topleft'):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if align == 'center':
        text_rect.center = (x, y)
    elif align == 'topright':
        text_rect.topright = (x, y)
    else: 
        text_rect.topleft = (x, y)
    screen.blit(text_surface, text_rect)


def draw_scoreboards(screen, player1, player2, font_small):
    pill_w = 150
    pill_h = 50
    pill_radius = 25

    def get_score_color_player1(score):
        return WHITE if score >= 0 else (255, 0, 0)

    def get_score_color_player2(score):
        return WHITE if score >= 0 else (50, 150, 255)

    p1_center_x = 20 + pill_w // 2
    p1_center_y = 70
    p1_rect = pygame.Rect(20, p1_center_y - pill_h // 2, pill_w, pill_h)

    pygame.draw.rect(screen, PLAYER1_COLOR, p1_rect, 0, pill_radius)
    pygame.draw.rect(screen, BLACK, p1_rect, 3, pill_radius)

    score_text = f"SCORE: {player1.score}"
    draw_text(screen, score_text, font_small, get_score_color_player1(player1.score), p1_center_x, p1_center_y, align='center')

    p2_center_x = SCREEN_WIDTH - 20 - pill_w // 2
    p2_center_y = 70
    p2_rect = pygame.Rect(SCREEN_WIDTH - 20 - pill_w, p2_center_y - pill_h // 2, pill_w, pill_h)

    pygame.draw.rect(screen, PLAYER2_COLOR, p2_rect, 0, pill_radius)
    pygame.draw.rect(screen, BLACK, p2_rect, 3, pill_radius)

    score_text = f"SCORE: {player2.score}"
    draw_text(screen, score_text, font_small, get_score_color_player2(player2.score), p2_center_x, p2_center_y, align='center')


def draw_central_item(screen, item_type, font_medium):
    center_x = SCREEN_WIDTH // 2
    center_y = POND_Y_START + POND_HEIGHT // 2
    
    if item_type == 'fish':
        screen.blit(FISH_IMG, (center_x - fish_width//2, center_y - fish_height//2))
    elif item_type == 'bomb':
        screen.blit(BOMB_IMG, (center_x - bomb_width//2, center_y - bomb_height//2))


def draw_feedback_icons(screen, game_state, font_medium):
    center_x = SCREEN_WIDTH // 2
    bottom_y = SCREEN_HEIGHT - 50

    instruction = "Catch the fish to earn points. Avoid bombs!"
    draw_text(screen, instruction, font_medium, WHITE,
              SCREEN_WIDTH // 2, POND_Y_START + 20, align='center')

    message = game_state.get('message', '')
    draw_text(screen, message, font_medium, SCORE_YELLOW,
              center_x, bottom_y, align='center')


def handle_pounce(player, game_state):
    if game_state['game_over'] or player.is_pouncing:
        return False

    player.is_pouncing = True
    player.paw_length = 1

    item_type = game_state.get('central_item')
    if not item_type:
        game_state['message'] = f"{player.name} missed! No item to catch."
        return True 

    game_state['central_item'] = None
    game_state['last_catch_time'] = pygame.time.get_ticks()
    game_state['item_spawn_time'] = 0

    global popup_text, popup_start_time

    if item_type == 'fish':
        player.score += 1
        popup_text = random.choice(["Yum!", "Mine!", "Got it!", "Hehe!"])
        player.last_item = 'fish'
    elif item_type == 'bomb':
        player.score -= 1
        popup_text = random.choice(["Ouch!!", "NOOO!", "Why?!", "Agh!"])
        player.last_item = 'bomb'

    popup_start_time = pygame.time.get_ticks()

    if player.score >= WIN_SCORE:
        game_state['game_over'] = True
        game_state['winner'] = player.name
        game_state['message'] = f"{player.name} REACHED {WIN_SCORE} POINTS AND WINS!"

    return True


def reset_game(player1, player2, game_state):
    player1.score = 0
    player2.score = 0
    player1.paw_length = 5
    player2.paw_length = 5
    player1.last_item = None
    player2.last_item = None
    game_state['game_over'] = False
    game_state['winner'] = None
    game_state['central_item'] = None
    game_state['last_catch_time'] = pygame.time.get_ticks()
    game_state['item_spawn_time'] = 0 
    game_state['message'] = "New reaction battle! First to 10 points wins."


def main():
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Catch the fish!")
    clock = pygame.time.Clock()

    font_large = pygame.font.Font(None, 64)
    font_medium = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 28)

    center_x = SCREEN_WIDTH // 2
    pause_rect = pygame.Rect(center_x - 405, 10, 40, 40)
    home_rect  = pygame.Rect(center_x - 455, 10, 40, 40)

    # --- TITLE SCREEN ---
    game_mode = show_title_screen(screen) or "PvP"

    # Initialize Players
    paw_center_y = POND_Y_START + POND_HEIGHT // 2  
    player1 = Player("Player 1 (W)", PLAYER1_COLOR, pygame.K_w, 0, paw_center_y)
    player2 = Player("Player 2 (Up)", PLAYER2_COLOR, pygame.K_UP, SCREEN_WIDTH, paw_center_y)

    # Game State
    game_state = {
        'game_over': False,
        'winner': None,
        'central_item': None,
        'last_catch_time': pygame.time.get_ticks(),
        'item_spawn_time': 0,
        'message': "Press 'W' or 'Up button' to grab!",
    }

    next_spawn_delay = random.randint(MIN_SPAWN_TIME, MAX_SPAWN_TIME)

    running = True
    while running:
        current_time = pygame.time.get_ticks()

        # --- Item Spawning Logic ---
        if not game_state['game_over'] and game_state['central_item'] is None:
            time_since_last_catch = current_time - game_state['last_catch_time']
            if time_since_last_catch > next_spawn_delay:
                if random.random() < FISH_CHANCE:
                    game_state['central_item'] = 'fish'
                else:
                    game_state['central_item'] = 'bomb'
                game_state['message'] = " "
                game_state['item_spawn_time'] = current_time
                next_spawn_delay = random.randint(MIN_SPAWN_TIME, MAX_SPAWN_TIME)

        # --- Timeout Logic ---
        if game_state['central_item'] is not None and not game_state['game_over']:
            time_visible = current_time - game_state['item_spawn_time']
            if time_visible > ITEM_TIMEOUT:
                game_state['central_item'] = None
                game_state['last_catch_time'] = current_time
                game_state['message'] = "Wait"

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    reset_game(player1, player2, game_state)

                if not game_state['game_over']:
                    if event.key == player1.control_key:
                        handle_pounce(player1, game_state)
                    elif game_mode == "PvP" and event.key == player2.control_key:
                        handle_pounce(player2, game_state)

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # --- FIXED: BUTTON LOGIC HERE ---
                if game_state['game_over']:
                    # Define the button areas exactly as they are drawn below
                    btn_w = 200
                    btn_h = 60
                    retry_rect_hit = pygame.Rect(SCREEN_WIDTH//2 - btn_w//2, SCREEN_HEIGHT//2 + 40, btn_w, btn_h)
                    home_rect_hit = pygame.Rect(SCREEN_WIDTH//2 - btn_w//2, SCREEN_HEIGHT//2 + 120, btn_w, btn_h)

                    if retry_rect_hit.collidepoint((mx, my)):
                        reset_game(player1, player2, game_state)
                    
                    if home_rect_hit.collidepoint((mx, my)):
                        game_mode = show_title_screen(screen)
                        reset_game(player1, player2, game_state)
                
                else:
                    # Only allow Pause/Home top-left buttons if game is NOT over
                    if pause_rect.collidepoint((mx, my)):
                        paused = True
                        while paused:
                            for e in pygame.event.get():
                                if e.type == pygame.QUIT:
                                    pygame.quit()
                                    sys.exit()
                                if e.type == pygame.MOUSEBUTTONDOWN:
                                    if pause_rect.collidepoint(e.pos):
                                        paused = False

                            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                            overlay.set_alpha(180)
                            overlay.fill((0, 0, 0))
                            screen.blit(overlay, (0, 0))

                            pause_font = pygame.font.Font(None, 64)
                            pause_text = pause_font.render("PAUSED", True, (255, 255, 255))
                            screen.blit(pause_text, (SCREEN_WIDTH//2 - pause_text.get_width()//2,
                                                    SCREEN_HEIGHT//2 - 40))

                            screen.blit(PAUSE_IMG, pause_rect)
                            screen.blit(HOME_IMG, home_rect)
                            pygame.display.flip()
                            clock.tick(15)

                    if home_rect.collidepoint((mx, my)):
                        game_mode = show_title_screen(screen)
                        reset_game(player1, player2, game_state)

        # --- Game Logic Update ---
        player1.update_animation()
        player2.update_animation()
        
        if game_mode == "PvC" and not game_state['game_over']:
            if game_state['central_item'] is not None:
                ai_delay = 150
                time_visible = current_time - game_state['item_spawn_time']
                if time_visible > ai_delay:
                    handle_pounce(player2, game_state)

        # --- Drawing ---
        screen.blit(BG, (0, 0))
        screen.blit(PAUSE_IMG, pause_rect)
        screen.blit(HOME_IMG, home_rect)

        draw_scoreboards(screen, player1, player2, font_small)
        player1.draw(screen)
        player2.draw(screen)

        if game_state['central_item']:
            draw_central_item(screen, game_state['central_item'], font_medium)

        if not game_state['game_over']:
            draw_feedback_icons(screen, game_state, font_medium)

        if game_state['game_over']:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            draw_text(screen, "GAME OVER", font_large, SCORE_YELLOW,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, align='center')
            draw_text(screen, f"{game_state['winner']} wins!", font_large, WHITE,
                      SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, align='center')

            btn_w = 200
            btn_h = 60

            retry_button = Button(
                SCREEN_WIDTH//2 - btn_w//2,
                SCREEN_HEIGHT//2 + 40,
                btn_w,
                btn_h,
                "RETRY",
                font_medium,
                WHITE,
                (255, 140, 0)
            )

            home_button = Button(
                SCREEN_WIDTH//2 - btn_w//2,
                SCREEN_HEIGHT//2 + 120,
                btn_w,
                btn_h,
                "HOME",
                font_medium,
                WHITE,
                (255, 140, 0)
            )
    
            retry_button.draw(screen)
            home_button.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()