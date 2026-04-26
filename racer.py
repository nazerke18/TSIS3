import pygame
import random
import time
from persistence import load_settings, save_score

WIDTH = 600
HEIGHT = 800
ROAD_X = 100
ROAD_W = 400
LANES = [150, 250, 350, 450]

WHITE = (255, 255, 255)
GRAY = (80, 80, 80)
GREEN = (30, 150, 60)
YELLOW = (255, 220, 0)
RED = (220, 50, 50)
BLACK = (0, 0, 0)

FONT = pygame.font.SysFont("Arial", 26)
SMALL = pygame.font.SysFont("Arial", 20)


class RacerGame:
    def __init__(self, screen, username):
        self.screen = screen
        self.username = username
        self.settings = load_settings()

        self.car_color = tuple(self.settings["car_color"])
        self.difficulty = self.settings["difficulty"]

        self.player = pygame.Rect(275, 650, 50, 80)

        self.speed = 5
        self.traffic_speed = 5
        self.coins = 0
        self.score = 0
        self.distance = 0
        self.finish_distance = 5000

        self.traffic = []
        self.obstacles = []
        self.powerups = []
        self.road_events = []

        self.spawn_timer = 0
        self.power_timer = 0
        self.event_timer = 0

        self.active_power = None
        self.power_end_time = 0
        self.shield = False

        self.running = True

        if self.difficulty == "easy":
            self.spawn_limit = 70
        elif self.difficulty == "medium":
            self.spawn_limit = 50
        else:
            self.spawn_limit = 35

    def safe_spawn_lane(self):
        possible = []

        for lane in LANES:
            if abs(lane - self.player.centerx) > 80:
                possible.append(lane)

        if not possible:
            return random.choice(LANES)

        return random.choice(possible)

    def draw_road(self):
        self.screen.fill(GREEN)
        pygame.draw.rect(self.screen, GRAY, (ROAD_X, 0, ROAD_W, HEIGHT))

        for x in [200, 300, 400]:
            for y in range(0, HEIGHT, 80):
                pygame.draw.rect(self.screen, WHITE, (x, y, 5, 40))

    def draw_player(self):
        pygame.draw.rect(self.screen, self.car_color, self.player, border_radius=8)

        if self.shield:
            pygame.draw.circle(self.screen, (80, 180, 255), self.player.center, 55, 3)

    def draw_ui(self):
        self.score = self.coins * 10 + self.distance

        text1 = FONT.render(f"Score: {self.score}", True, WHITE)
        text2 = FONT.render(f"Coins: {self.coins}", True, WHITE)
        text3 = FONT.render(f"Distance: {self.distance}/{self.finish_distance}", True, WHITE)

        self.screen.blit(text1, (10, 10))
        self.screen.blit(text2, (10, 45))
        self.screen.blit(text3, (10, 80))

        if self.active_power:
            remain = max(0, int(self.power_end_time - time.time()))
            power_text = SMALL.render(f"Power: {self.active_power} {remain}s", True, YELLOW)
            self.screen.blit(power_text, (390, 10))

    def spawn_traffic(self):
        lane = self.safe_spawn_lane()
        car = pygame.Rect(lane - 25, -100, 50, 80)
        self.traffic.append(car)

    def spawn_obstacle(self):
        lane = self.safe_spawn_lane()
        kind = random.choice(["barrier", "oil", "pothole"])
        rect = pygame.Rect(lane - 30, -60, 60, 35)
        self.obstacles.append({"rect": rect, "type": kind})

    def spawn_powerup(self):
        lane = self.safe_spawn_lane()
        kind = random.choice(["Nitro", "Shield", "Repair"])
        rect = pygame.Rect(lane - 20, -50, 40, 40)
        self.powerups.append({
            "rect": rect,
            "type": kind,
            "created": time.time()
        })

    def spawn_road_event(self):
        lane = random.choice(LANES)
        kind = random.choice(["speed_bump", "nitro_strip", "moving_barrier"])
        rect = pygame.Rect(lane - 35, -60, 70, 30)
        direction = random.choice([-2, 2])

        self.road_events.append({
            "rect": rect,
            "type": kind,
            "direction": direction
        })

    def update_spawns(self):
        self.spawn_timer += 1
        self.power_timer += 1
        self.event_timer += 1

        scaling = max(15, self.spawn_limit - self.distance // 400)

        if self.spawn_timer > scaling:
            if random.random() < 0.6:
                self.spawn_traffic()
            else:
                self.spawn_obstacle()
            self.spawn_timer = 0

        if self.power_timer > 250:
            self.spawn_powerup()
            self.power_timer = 0

        if self.event_timer > 180:
            self.spawn_road_event()
            self.event_timer = 0

    def move_objects(self):
        current_speed = self.speed

        if self.active_power == "Nitro":
            current_speed += 4

        for car in self.traffic:
            car.y += self.traffic_speed + self.distance // 800

        for item in self.obstacles:
            item["rect"].y += current_speed

        for p in self.powerups:
            p["rect"].y += current_speed

        for e in self.road_events:
            e["rect"].y += current_speed

            if e["type"] == "moving_barrier":
                e["rect"].x += e["direction"]

                if e["rect"].x < ROAD_X or e["rect"].x > ROAD_X + ROAD_W - e["rect"].w:
                    e["direction"] *= -1

        self.traffic = [c for c in self.traffic if c.y < HEIGHT + 100]
        self.obstacles = [o for o in self.obstacles if o["rect"].y < HEIGHT + 100]
        self.road_events = [e for e in self.road_events if e["rect"].y < HEIGHT + 100]

        self.powerups = [
            p for p in self.powerups
            if p["rect"].y < HEIGHT + 100 and time.time() - p["created"] < 6
        ]

        self.distance += 1

    def handle_collision(self):
        for car in self.traffic:
            if self.player.colliderect(car):
                if self.shield:
                    self.shield = False
                    self.traffic.remove(car)
                    return True
                return False

        for item in self.obstacles:
            if self.player.colliderect(item["rect"]):
                if item["type"] == "oil":
                    self.player.x += random.choice([-40, 40])
                elif item["type"] == "pothole":
                    self.speed = max(3, self.speed - 1)
                elif item["type"] == "barrier":
                    if self.shield:
                        self.shield = False
                        self.obstacles.remove(item)
                        return True
                    return False

        for event in self.road_events:
            if self.player.colliderect(event["rect"]):
                if event["type"] == "nitro_strip":
                    self.active_power = "Nitro"
                    self.power_end_time = time.time() + 4

                elif event["type"] == "speed_bump":
                    self.speed = max(3, self.speed - 1)

                elif event["type"] == "moving_barrier":
                    if self.shield:
                        self.shield = False
                        self.road_events.remove(event)
                        return True
                    return False

        for power in self.powerups:
            if self.player.colliderect(power["rect"]):
                self.use_powerup(power["type"])
                self.powerups.remove(power)
                break

        return True

    def use_powerup(self, power_type):
        if self.active_power and time.time() < self.power_end_time:
            return

        if power_type == "Nitro":
            self.active_power = "Nitro"
            self.power_end_time = time.time() + 4

        elif power_type == "Shield":
            self.active_power = "Shield"
            self.power_end_time = time.time() + 8
            self.shield = True

        elif power_type == "Repair":
            self.active_power = "Repair"
            self.power_end_time = time.time() + 1

            if self.obstacles:
                self.obstacles.pop(0)

    def update_power(self):
        if self.active_power and time.time() > self.power_end_time:
            if self.active_power == "Shield":
                self.shield = False

            self.active_power = None

    def draw_objects(self):
        for car in self.traffic:
            pygame.draw.rect(self.screen, RED, car, border_radius=8)

        for item in self.obstacles:
            rect = item["rect"]

            if item["type"] == "barrier":
                color = (180, 80, 30)
            elif item["type"] == "oil":
                color = BLACK
            else:
                color = (100, 60, 40)

            pygame.draw.rect(self.screen, color, rect, border_radius=6)

        for p in self.powerups:
            rect = p["rect"]

            if p["type"] == "Nitro":
                color = (0, 200, 255)
            elif p["type"] == "Shield":
                color = (120, 120, 255)
            else:
                color = (0, 255, 100)

            pygame.draw.ellipse(self.screen, color, rect)
            txt = SMALL.render(p["type"][0], True, BLACK)
            self.screen.blit(txt, (rect.x + 13, rect.y + 8))

        for e in self.road_events:
            rect = e["rect"]

            if e["type"] == "speed_bump":
                color = (255, 180, 0)
            elif e["type"] == "nitro_strip":
                color = (0, 255, 255)
            else:
                color = (200, 50, 50)

            pygame.draw.rect(self.screen, color, rect, border_radius=5)

    def handle_keys(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and self.player.x > ROAD_X:
            self.player.x -= 7

        if keys[pygame.K_RIGHT] and self.player.x < ROAD_X + ROAD_W - self.player.w:
            self.player.x += 7

        if keys[pygame.K_UP] and self.player.y > 0:
            self.player.y -= 5

        if keys[pygame.K_DOWN] and self.player.y < HEIGHT - self.player.h:
            self.player.y += 5

    def run(self):
        clock = pygame.time.Clock()

        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

            self.handle_keys()
            self.update_spawns()
            self.move_objects()
            self.update_power()

            alive = self.handle_collision()

            self.draw_road()
            self.draw_objects()
            self.draw_player()
            self.draw_ui()

            pygame.display.update()

            if not alive:
                save_score(self.username, self.score, self.coins, self.distance)
                return "game_over", self.score, self.coins, self.distance

            if self.distance >= self.finish_distance:
                self.score += 500
                save_score(self.username, self.score, self.coins, self.distance)
                return "game_over", self.score, self.coins, self.distance

            clock.tick(60)