import pygame
from ui import main_menu, username_screen, leaderboard_screen, settings_screen, game_over_screen
from racer import RacerGame

pygame.init()

WIDTH = 600
HEIGHT = 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS3 Racer")


def main():
    while True:
        choice = main_menu(screen)

        if choice == "play":
            username = username_screen(screen)

            if username is None:
                break

            while True:
                game = RacerGame(screen, username)
                result = game.run()

                if result == "quit":
                    return

                status, score, coins, distance = result
                action = game_over_screen(screen, score, coins, distance)

                if action == "retry":
                    continue

                elif action == "menu":
                    break

                elif action == "quit":
                    return

        elif choice == "leaderboard":
            leaderboard_screen(screen)

        elif choice == "settings":
            settings_screen(screen)

        elif choice == "quit":
            break

    pygame.quit()


main()