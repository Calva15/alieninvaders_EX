import pygame
import sys
import random
import math

# --- Constants ---
WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 80)
RED = (255, 60, 60)
CYAN = (0, 220, 255)
YELLOW = (255, 220, 0)
GRAY = (120, 120, 120)
ORANGE = (255, 140, 0)
PURPLE = (180, 80, 255)
PINK = (255, 100, 200)

COLS, ROWS = 10, 4
ALIEN_W, ALIEN_H = 44, 32
H_GAP, V_GAP = 12, 14
GRID_TOP = 80

PLAYER_SPEED = 5
BULLET_SPEED = 9
ALIEN_BULLET_SPEED = 4
ALIEN_DROP = 18
ALIEN_SHOOT_INTERVAL = 55

BOSS_EVERY = 3          # boss appears every N waves
BOSS_HP_BASE = 15       # HP for wave-1 boss; scales each boss wave
BOSS_W, BOSS_H = 120, 70


# --- Draw Helpers ---

def draw_player(surf, x, y):
    pts = [
        (x + 22, y),
        (x + 38, y + 20), (x + 44, y + 20), (x + 38, y + 28),
        (x + 26, y + 22), (x + 22, y + 28), (x + 18, y + 22),
        (x + 6,  y + 28), (x,      y + 20), (x + 6,  y + 20),
    ]
    pygame.draw.polygon(surf, GREEN, pts)
    pygame.draw.circle(surf, CYAN, (x + 22, y + 16), 6)


def draw_alien(surf, x, y, row, frame):
    colors = [RED, ORANGE, CYAN, YELLOW]
    color = colors[row % len(colors)]
    blink = (frame // 20) % 2
    pygame.draw.rect(surf, color, (x + 8,  y + 8, ALIEN_W - 16, ALIEN_H - 10), border_radius=4)
    pygame.draw.rect(surf, color, (x + 14, y + 2, ALIEN_W - 28, 10), border_radius=3)
    eye_y = y + 12
    pygame.draw.circle(surf, BLACK, (x + 16, eye_y), 4)
    pygame.draw.circle(surf, BLACK, (x + ALIEN_W - 16, eye_y), 4)
    pygame.draw.circle(surf, WHITE, (x + 16 + blink, eye_y - 1), 2)
    pygame.draw.circle(surf, WHITE, (x + ALIEN_W - 16 + blink, eye_y - 1), 2)
    pygame.draw.line(surf, color, (x + 14, y + 2), (x + 8,  y - 6), 2)
    pygame.draw.line(surf, color, (x + ALIEN_W - 14, y + 2), (x + ALIEN_W - 8, y - 6), 2)
    pygame.draw.circle(surf, color, (x + 8,  y - 6), 3)
    pygame.draw.circle(surf, color, (x + ALIEN_W - 8, y - 6), 3)
    leg_y = y + ALIEN_H - 4
    for lx in [x + 10, x + 20, x + ALIEN_W - 20, x + ALIEN_W - 10]:
        pygame.draw.line(surf, color, (lx, leg_y - 6), (lx + (2 if blink else -2), leg_y + 2), 2)


def draw_boss(surf, bx, by, hp, max_hp, frame):
    """Chunky boss alien with health bar and animated details."""
    pulse = abs(math.sin(frame * 0.05))
    core = (
        int(180 + 60 * pulse),
        int(40 + 30 * pulse),
        int(255 - 60 * pulse),
    )
    # Body
    pygame.draw.rect(surf, PURPLE, (bx + 10, by + 20, BOSS_W - 20, BOSS_H - 24), border_radius=8)
    # Head dome
    pygame.draw.ellipse(surf, PURPLE, (bx + 20, by, BOSS_W - 40, 40))
    # Core glow
    pygame.draw.ellipse(surf, core, (bx + BOSS_W // 2 - 16, by + 22, 32, 22))
    # Eyes
    blink = (frame // 15) % 2
    for ex in [bx + 34, bx + BOSS_W - 34]:
        pygame.draw.circle(surf, RED,   (ex, by + 14), 8)
        pygame.draw.circle(surf, WHITE, (ex + blink, by + 12), 3)
    # Claws
    for side, sign in [(-1, -1), (1, 1)]:
        cx = bx + (10 if side == -1 else BOSS_W - 10)
        pygame.draw.line(surf, PURPLE, (cx, by + 30), (cx + sign * 20, by + 50), 4)
        pygame.draw.circle(surf, PINK, (cx + sign * 20, by + 50), 6)
    # Health bar
    bar_x, bar_y, bar_w, bar_h = bx, by - 18, BOSS_W, 10
    pygame.draw.rect(surf, GRAY,  (bar_x, bar_y, bar_w, bar_h), border_radius=4)
    filled = int(bar_w * (hp / max_hp))
    bar_color = GREEN if hp / max_hp > 0.5 else YELLOW if hp / max_hp > 0.25 else RED
    if filled > 0:
        pygame.draw.rect(surf, bar_color, (bar_x, bar_y, filled, bar_h), border_radius=4)
    pygame.draw.rect(surf, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)


def draw_bullet(surf, x, y, color=GREEN):
    pygame.draw.rect(surf, color, (x, y, 4, 14), border_radius=2)


def draw_hud(surf, font, score, lives, hi_score, wave):
    surf.blit(font.render(f"Score: {score}", True, WHITE), (14, 10))
    surf.blit(font.render(f"Wave: {wave}",   True, CYAN),  (14, 32))
    hi = font.render(f"Best: {hi_score}", True, GRAY)
    surf.blit(hi, (WIDTH // 2 - hi.get_width() // 2, 10))
    for i in range(lives):
        draw_player(surf, WIDTH - 60 - i * 36, 4)


def draw_stars(surf, stars):
    for sx, sy, bright in stars:
        pygame.draw.circle(surf, (bright, bright, bright), (sx, sy), 1)


# --- Classes ---

class Alien:
    def __init__(self, col, row, wave_speed=1.0):
        self.col = col
        self.row = row
        self.x = _grid_left() + col * (ALIEN_W + H_GAP)
        self.y = GRID_TOP + row * (ALIEN_H + V_GAP)
        self.alive = True

    def draw(self, surf, frame):
        if self.alive:
            draw_alien(surf, int(self.x), int(self.y), self.row, frame)


def _grid_left():
    return (WIDTH - (COLS * ALIEN_W + (COLS - 1) * H_GAP)) // 2


class Bullet:
    def __init__(self, x, y, dy, color=GREEN, dx=0):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.color = color
        self.alive = True

    def update(self):
        self.x += self.dx
        self.y += self.dy
        if self.y < -20 or self.y > HEIGHT + 20 or self.x < -20 or self.x > WIDTH + 20:
            self.alive = False

    def draw(self, surf):
        draw_bullet(surf, int(self.x), int(self.y), self.color)

    def rect(self):
        return pygame.Rect(self.x, self.y, 4, 14)


class Boss:
    PHASE_SWEEP   = "sweep"
    PHASE_DIVE    = "dive"
    PHASE_RETREAT = "retreat"

    def __init__(self, wave_number):
        self.x = WIDTH // 2 - BOSS_W // 2
        self.y = 60
        self.boss_wave = (wave_number // BOSS_EVERY)          # which boss encounter this is
        self.max_hp = BOSS_HP_BASE + (self.boss_wave - 1) * 8
        self.hp = self.max_hp
        self.alive = True

        self.phase = self.PHASE_SWEEP
        self.phase_timer = 0
        self.dx = 2.5 + self.boss_wave * 0.4
        self.shoot_timer = 0
        self.shoot_interval = max(30, 55 - self.boss_wave * 4)
        self.dive_target_y = HEIGHT // 2
        self.home_y = 60

    def update(self, frame):
        self.phase_timer += 1

        if self.phase == self.PHASE_SWEEP:
            self.x += self.dx
            if self.x <= 10 or self.x + BOSS_W >= WIDTH - 10:
                self.dx *= -1
            if self.phase_timer > 180:          # dive every ~3 s
                self.phase = self.PHASE_DIVE
                self.phase_timer = 0

        elif self.phase == self.PHASE_DIVE:
            self.y += 3
            if self.y >= self.dive_target_y:
                self.phase = self.PHASE_RETREAT
                self.phase_timer = 0

        elif self.phase == self.PHASE_RETREAT:
            self.y -= 3
            if self.y <= self.home_y:
                self.y = self.home_y
                self.phase = self.PHASE_SWEEP
                self.phase_timer = 0

    def shoot(self):
        """Return a list of new bullets (spread shot)."""
        self.shoot_timer += 1
        if self.shoot_timer < self.shoot_interval:
            return []
        self.shoot_timer = 0
        cx = self.x + BOSS_W // 2 - 2
        by = self.y + BOSS_H
        bullets = []
        # Spread: 3 or 5 bullets depending on boss encounter number
        angles = [-20, 0, 20] if self.boss_wave < 3 else [-30, -15, 0, 15, 30]
        for angle in angles:
            rad = math.radians(90 + angle)
            speed = ALIEN_BULLET_SPEED + self.boss_wave * 0.5
            bullets.append(Bullet(cx, by, speed * math.sin(rad) * -1 + speed,
                                  PINK, speed * math.cos(rad)))
        # Simpler: just straight + angled
        bullets = []
        for angle in angles:
            rad = math.radians(angle)
            spd = ALIEN_BULLET_SPEED + self.boss_wave * 0.3
            bullets.append(Bullet(cx, by, spd, PINK, math.sin(rad) * spd))
        return bullets

    def hit(self):
        self.hp -= 1
        if self.hp <= 0:
            self.alive = False

    def rect(self):
        return pygame.Rect(self.x + 10, self.y, BOSS_W - 20, BOSS_H)

    def draw(self, surf, frame):
        if self.alive:
            draw_boss(surf, int(self.x), int(self.y), self.hp, self.max_hp, frame)


# --- Game ---

class Game:
    def __init__(self, hi_score=0):
        self.hi_score = hi_score
        self.stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT),
                       random.randint(60, 200)) for _ in range(80)]
        self.wave = 0
        self.reset_player()
        self.next_wave()

    def reset_player(self):
        self.player_x = WIDTH // 2 - 22
        self.player_y = HEIGHT - 68
        self.lives = 3
        self.score = 0
        self.shoot_cooldown = 0
        self.bullets = []
        self.alien_bullets = []
        self.frame = 0
        self.game_over = False
        self.paused = False
        self.wave_banner_timer = 0

    def next_wave(self):
        self.wave += 1
        self.bullets = []
        self.alien_bullets = []
        self.wave_banner_timer = 120   # show banner for 2 seconds

        is_boss_wave = (self.wave % BOSS_EVERY == 0)

        if is_boss_wave:
            self.boss = Boss(self.wave)
            self.aliens = []
        else:
            self.boss = None
            speed_mult = 1.0 + (self.wave - 1) * 0.12
            self.alien_dx = speed_mult * 1.2
            self.alien_shoot_interval = max(25, ALIEN_SHOOT_INTERVAL - self.wave * 3)
            self.alien_shoot_timer = 0
            self.aliens = [Alien(c, r) for r in range(ROWS) for c in range(COLS)]

    def alive_aliens(self):
        return [a for a in self.aliens if a.alive]

    def move_aliens(self):
        alive = self.alive_aliens()
        if not alive:
            return
        rightmost = max(a.x + ALIEN_W for a in alive)
        leftmost  = min(a.x for a in alive)
        if rightmost >= WIDTH - 10 or leftmost <= 10:
            for a in alive:
                a.y += ALIEN_DROP
            self.alien_dx *= -1.04
        for a in alive:
            a.x += self.alien_dx
        if any(a.y + ALIEN_H >= self.player_y for a in alive):
            self.game_over = True

    def alien_shoot(self):
        self.alien_shoot_timer += 1
        if self.alien_shoot_timer < self.alien_shoot_interval:
            return
        self.alien_shoot_timer = 0
        alive = self.alive_aliens()
        if not alive:
            return
        cols = {}
        for a in alive:
            if a.col not in cols or a.row > cols[a.col].row:
                cols[a.col] = a
        shooter = random.choice(list(cols.values()))
        bx = shooter.x + ALIEN_W // 2 - 2
        by = shooter.y + ALIEN_H
        self.alien_bullets.append(Bullet(bx, by, ALIEN_BULLET_SPEED, RED))

    def update(self, keys_held):
        if self.game_over or self.paused:
            return

        self.frame += 1
        if self.wave_banner_timer > 0:
            self.wave_banner_timer -= 1

        # Player move
        if keys_held[pygame.K_LEFT] or keys_held[pygame.K_a]:
            self.player_x = max(0, self.player_x - PLAYER_SPEED)
        if keys_held[pygame.K_RIGHT] or keys_held[pygame.K_d]:
            self.player_x = min(WIDTH - ALIEN_W, self.player_x + PLAYER_SPEED)

        # Player shoot
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if (keys_held[pygame.K_SPACE] or keys_held[pygame.K_UP]) and self.shoot_cooldown == 0:
            bx = self.player_x + 20
            by = self.player_y
            self.bullets.append(Bullet(bx, by, -BULLET_SPEED, GREEN))
            self.shoot_cooldown = 18

        # Update bullets
        for b in self.bullets + self.alien_bullets:
            b.update()
        self.bullets       = [b for b in self.bullets       if b.alive]
        self.alien_bullets = [b for b in self.alien_bullets if b.alive]

        is_boss_wave = (self.wave % BOSS_EVERY == 0)

        if is_boss_wave and self.boss:
            self.boss.update(self.frame)
            new_shots = self.boss.shoot()
            self.alien_bullets.extend(new_shots)

            # Player bullets vs boss
            for b in self.bullets:
                if b.rect().colliderect(self.boss.rect()):
                    b.alive = False
                    self.boss.hit()
                    if not self.boss.alive:
                        self.score += 500 + self.boss.boss_wave * 200
                        self.hi_score = max(self.hi_score, self.score)
            self.bullets = [b for b in self.bullets if b.alive]

            if not self.boss.alive:
                self.next_wave()
        else:
            self.move_aliens()
            self.alien_shoot()

            # Player bullets vs aliens
            for b in self.bullets:
                for a in self.alive_aliens():
                    ar = pygame.Rect(a.x + 6, a.y + 2, ALIEN_W - 12, ALIEN_H - 4)
                    if b.rect().colliderect(ar):
                        a.alive = False
                        b.alive = False
                        self.score += (ROWS - a.row) * 10
                        self.hi_score = max(self.hi_score, self.score)
            self.bullets = [b for b in self.bullets if b.alive]

            if not self.alive_aliens():
                self.next_wave()

        # Alien bullets vs player
        pr = pygame.Rect(self.player_x + 6, self.player_y + 2, ALIEN_W - 10, 26)
        for b in self.alien_bullets:
            if b.rect().colliderect(pr):
                b.alive = False
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
        self.alien_bullets = [b for b in self.alien_bullets if b.alive]

    def draw(self, surf, font, big_font, small_font):
        surf.fill(BLACK)
        draw_stars(surf, self.stars)

        draw_player(surf, self.player_x, self.player_y)

        is_boss_wave = (self.wave % BOSS_EVERY == 0)
        if is_boss_wave and self.boss:
            self.boss.draw(surf, self.frame)
        else:
            for a in self.aliens:
                a.draw(surf, self.frame)

        for b in self.bullets:
            b.draw(surf)
        for b in self.alien_bullets:
            b.draw(surf)

        draw_hud(surf, font, self.score, self.lives, self.hi_score, self.wave)

        # Wave banner
        if self.wave_banner_timer > 0:
            alpha = min(255, self.wave_banner_timer * 4)
            if is_boss_wave:
                label = f"⚠  BOSS WAVE  ⚠"
                color = RED
            else:
                label = f"Wave {self.wave}"
                color = CYAN
            msg = big_font.render(label, True, color)
            x = WIDTH // 2 - msg.get_width() // 2
            y = HEIGHT // 2 - 30
            surf.blit(msg, (x, y))

        if self.paused:
            msg = big_font.render("PAUSED", True, WHITE)
            surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 30))

        if self.game_over:
            msg = big_font.render("GAME OVER", True, RED)
            sub = font.render(f"Final score: {self.score}   |   R to restart", True, GRAY)
            surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 40))
            surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 20))


# --- Main ---

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Alien Invaders")
    clock = pygame.time.Clock()

    font       = pygame.font.SysFont("consolas", 18)
    big_font   = pygame.font.SysFont("consolas", 46, bold=True)
    small_font = pygame.font.SysFont("consolas", 14)

    game = Game()

    while True:
        keys_held = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    game.paused = not game.paused
                if event.key == pygame.K_r:
                    game = Game(hi_score=game.hi_score)

        game.update(keys_held)
        game.draw(screen, font, big_font, small_font)
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()