import pygame
from persistence import load_leaderboard, load_settings, save_settings

WIDTH = 600
HEIGHT = 800

pygame.font.init()
FONT = pygame.font.SysFont("Arial", 32)
SMALL = pygame.font.SysFont("Arial", 24)


def draw_text(screen, text, x, y, color=(255, 255, 255), font=FONT):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))


def button(screen, text, rect, mouse_pos):
    color = (90, 90, 90) if rect.collidepoint(mouse_pos) else (60, 60, 60)
    pygame.draw.rect(screen, color, rect, border_radius=10)
    pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

    img = SMALL.render(text, True, (255, 255, 255))
    screen.blit(img, (rect.x + 20, rect.y + 12))


def username_screen(screen):
    name = ""
    clock = pygame.time.Clock()

    while True:
        screen.fill((20, 20, 20))
        draw_text(screen, "Enter username:", 170, 250)
        pygame.draw.rect(screen, (255, 255, 255), (150, 320, 300, 50), 2)
        draw_text(screen, name, 165, 325)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name.strip():
                    return name

                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]

                else:
                    name += event.unicode

        clock.tick(60)


def main_menu(screen):
    clock = pygame.time.Clock()

    buttons = {
        "play": pygame.Rect(200, 250, 200, 55),
        "leaderboard": pygame.Rect(200, 320, 200, 55),
        "settings": pygame.Rect(200, 390, 200, 55),
        "quit": pygame.Rect(200, 460, 200, 55)
    }

    while True:
        mouse = pygame.mouse.get_pos()
        screen.fill((25, 25, 25))
        draw_text(screen, "TSIS3 RACER", 185, 150)

        for key, rect in buttons.items():
            button(screen, key.capitalize(), rect, mouse)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN:
                for key, rect in buttons.items():
                    if rect.collidepoint(mouse):
                        return key

        clock.tick(60)


def leaderboard_screen(screen):
    clock = pygame.time.Clock()
    back = pygame.Rect(220, 700, 160, 50)

    while True:
        mouse = pygame.mouse.get_pos()
        screen.fill((20, 20, 20))

        draw_text(screen, "Leaderboard TOP 10", 145, 60)
        data = load_leaderboard()

        y = 130
        for i, item in enumerate(data, 1):
            text = f"{i}. {item['name']} | Score: {item['score']} | Dist: {item['distance']}"
            draw_text(screen, text, 50, y, font=SMALL)
            y += 45

        button(screen, "Back", back, mouse)
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if back.collidepoint(mouse):
                    return

        clock.tick(60)


def settings_screen(screen):
    clock = pygame.time.Clock()
    settings = load_settings()

    sound_btn = pygame.Rect(190, 220, 230, 50)
    color_btn = pygame.Rect(190, 300, 230, 50)
    diff_btn = pygame.Rect(190, 380, 230, 50)
    back_btn = pygame.Rect(220, 650, 160, 50)

    colors = [[40, 120, 255], [255, 60, 60], [60, 220, 90]]
    difficulties = ["easy", "medium", "hard"]

    while True:
        mouse = pygame.mouse.get_pos()
        screen.fill((20, 20, 20))

        draw_text(screen, "Settings", 240, 120)

        button(screen, f"Sound: {settings['sound']}", sound_btn, mouse)
        button(screen, "Change car color", color_btn, mouse)
        button(screen, f"Difficulty: {settings['difficulty']}", diff_btn, mouse)
        button(screen, "Back", back_btn, mouse)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings(settings)
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if sound_btn.collidepoint(mouse):
                    settings["sound"] = not settings["sound"]

                elif color_btn.collidepoint(mouse):
                    current = colors.index(settings["car_color"])
                    settings["car_color"] = colors[(current + 1) % len(colors)]

                elif diff_btn.collidepoint(mouse):
                    current = difficulties.index(settings["difficulty"])
                    settings["difficulty"] = difficulties[(current + 1) % len(difficulties)]

                elif back_btn.collidepoint(mouse):
                    save_settings(settings)
                    return

        clock.tick(60)


def game_over_screen(screen, score, coins, distance):
    clock = pygame.time.Clock()

    retry = pygame.Rect(200, 470, 200, 55)
    menu = pygame.Rect(200, 540, 200, 55)

    while True:
        mouse = pygame.mouse.get_pos()
        screen.fill((30, 20, 20))

        draw_text(screen, "Game Over", 220, 180)
        draw_text(screen, f"Score: {score}", 220, 260, font=SMALL)
        draw_text(screen, f"Coins: {coins}", 220, 300, font=SMALL)
        draw_text(screen, f"Distance: {distance}", 220, 340, font=SMALL)

        button(screen, "Retry", retry, mouse)
        button(screen, "Main Menu", menu, mouse)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if retry.collidepoint(mouse):
                    return "retry"

                if menu.collidepoint(mouse):
                    return "menu"

        clock.tick(60)