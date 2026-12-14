"""Game state machine and main loop."""
import asyncio         
import pygame
import random
import math
from . import settings
from . import ui
from .camera import Camera
from .player import Player
from .enemy import Enemy
from .particle import Particle


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "MENU"
        self.world_w = settings.WORLD_SIZE
        self.world_h = settings.WORLD_SIZE
        self.bg = self._build_bg()
        self.high_score = 0

        self.player = None
        self.enemies = []
        self.projectiles = []
        self.particles = []
        self.camera = None
        self.time = 0.0
        self.score = 0
        self.spawn_timer = 1.0
        self.spawn_interval = settings.SPAWN_START_INTERVAL
        self.shake = 0.0
        self.upgrade_choices = None
        self.upgrade_rects = []

    # --- init helpers ---
    def _build_bg(self):
        surf = pygame.Surface((self.world_w, self.world_h))
        surf.fill(settings.BLACK)
        step = 80
        for x in range(0, self.world_w, step):
            pygame.draw.line(surf, settings.GRID,
                             (x, 0), (x, self.world_h))
        for y in range(0, self.world_h, step):
            pygame.draw.line(surf, settings.GRID,
                             (0, y), (self.world_w, y))
        pygame.draw.rect(surf, settings.CYAN_DIM,
                         (0, 0, self.world_w, self.world_h), 4)
        return surf

    def _reset(self):
        cx = self.world_w / 2
        cy = self.world_h / 2
        self.player = Player(cx, cy)
        self.enemies = []
        self.projectiles = []
        self.particles = []
        self.camera = Camera(settings.WIDTH, settings.HEIGHT)
        self.camera._ox = max(0, cx - settings.WIDTH / 2)
        self.camera._oy = max(0, cy - settings.HEIGHT / 2)
        self.time = 0.0
        self.score = 0
        self.spawn_timer = 1.2
        self.spawn_interval = settings.SPAWN_START_INTERVAL
        self.shake = 0.0
        self.upgrade_choices = None
        self.upgrade_rects = []

    # --- main loop ---
    async def run(self):
        while self.running:
            dt = self.clock.tick(settings.FPS) / 1000.0
            dt = min(dt, 0.05)
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()
            await asyncio.sleep(0)   # <-- TAMBAH INI (masih di dalam while)

    # --- input ---
    def _handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.running = False

            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    if self.state == "PLAYING":
                        self.state = "PAUSED"
                    elif self.state == "PAUSED":
                        self.state = "PLAYING"

                elif e.key == pygame.K_SPACE:
                    if self.state == "MENU":
                        self._reset()
                        self.state = "PLAYING"
                    elif self.state == "PLAYING":
                        self.player.try_dash()
                    elif self.state == "GAME_OVER":
                        self.state = "MENU"

                elif e.key == pygame.K_r:
                    if self.state == "GAME_OVER":
                        self._reset()
                        self.state = "PLAYING"

                elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    if self.state == "LEVEL_UP":
                        self._apply_upgrade(e.key - pygame.K_1)

            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.state == "LEVEL_UP":
                    for i, r in enumerate(self.upgrade_rects):
                        if r.collidepoint(e.pos):
                            self._apply_upgrade(i)
                            break

    def _apply_upgrade(self, idx):
        if not self.upgrade_choices or idx < 0 or idx >= len(self.upgrade_choices):
            return
        choice = self.upgrade_choices[idx]
        self._do_upgrade(choice["id"])
        self.upgrade_choices = None
        self.upgrade_rects = []
        self.state = "PLAYING"

    def _do_upgrade(self, uid):
        p = self.player
        if uid == "dmg":
            p.damage_mult *= 1.25
        elif uid == "rate":
            p.attack_speed *= 1.22
        elif uid == "spd":
            p.speed_mult *= 1.15
        elif uid == "hp":
            p.max_hp += 30
            p.hp = min(p.max_hp, p.hp + 30)
        elif uid == "multi":
            p.bullets_per_shot += 1
        elif uid == "pierce":
            p.pierce += 1
        elif uid == "dash":
            p.dash_cooldown_mult *= 0.75

    # --- update ---
    def _update(self, dt):
        if self.state != "PLAYING":
            return

        self.time += dt
        if self.shake > 0:
            self.shake = max(0.0, self.shake - dt * 40)

        keys = pygame.key.get_pressed()
        mouse_screen = pygame.mouse.get_pos()
        mouse_world = self.camera.screen_to_world(mouse_screen)

        # player
        self.player.update(dt, keys, mouse_world,
                           self.world_w, self.world_h)
        if pygame.mouse.get_pressed()[0]:
            self.player.try_shoot(self.projectiles)

        # camera
        self.camera.follow(self.player, self.world_w, self.world_h, dt)

        # spawning
        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and len(self.enemies) < settings.MAX_ENEMIES:
            self._spawn_enemy()
            self.spawn_interval = max(settings.SPAWN_MIN_INTERVAL,
                                      self.spawn_interval *
                                      settings.SPAWN_INTERVAL_DECAY)
            self.spawn_timer = self.spawn_interval

        # enemies
        for e in self.enemies:
            e.update(dt, self.player, self.projectiles,
                     self.world_w, self.world_h)
            if not e.alive:
                self.score += e.xp
                self.player.xp += e.xp
                for _ in range(10):
                    self.particles.append(
                        Particle(e.x, e.y, e.color))
        self.enemies = [e for e in self.enemies if e.alive]

        # XP -> level up
        if self.player.xp >= self.player.xp_to_next:
            self.player.xp -= self.player.xp_to_next
            self.player.level += 1
            self.player.xp_to_next = int(self.player.xp_to_next * 1.4)
            self._enter_level_up()
            return

        # projectiles
        for p in self.projectiles:
            p.update(dt, self.world_w, self.world_h)
            if p.owner == "player":
                for e in self.enemies:
                    if not e.alive:
                        continue
                    if math.hypot(p.x - e.x, p.y - e.y) < \
                            e.radius + p.radius:
                        e.take_damage(p.damage)
                        self.shake = max(self.shake, 4)
                        for _ in range(3):
                            self.particles.append(
                                Particle(p.x, p.y, p.color))
                        if p.pierce > 0:
                            p.pierce -= 1
                        else:
                            p.alive = False
                        break
            else:
                if math.hypot(p.x - self.player.x,
                              p.y - self.player.y) < \
                        self.player.radius + p.radius:
                    self.player.take_damage(p.damage)
                    self.shake = max(self.shake, 8)
                    p.alive = False
        self.projectiles = [p for p in self.projectiles if p.alive]

        # enemy contact damage
        for e in self.enemies:
            if math.hypot(e.x - self.player.x,
                          e.y - self.player.y) < \
                    e.radius + self.player.radius:
                self.player.take_damage(e.damage * dt * 3.5)

        # particles
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

        # death
        if not self.player.alive:
            self.high_score = max(self.high_score, self.score)
            self.state = "GAME_OVER"

    def _spawn_enemy(self):
        side = random.choice(("top", "bottom", "left", "right"))
        m = 80
        if side == "top":
            x = random.uniform(m, self.world_w - m); y = m
        elif side == "bottom":
            x = random.uniform(m, self.world_w - m); y = self.world_h - m
        elif side == "left":
            x = m; y = random.uniform(m, self.world_h - m)
        else:
            x = self.world_w - m; y = random.uniform(m, self.world_h - m)

        pool = ["grunt"]
        if self.time > settings.UNLOCK_SHOOTER:
            pool.append("shooter")
        if self.time > settings.UNLOCK_TANK:
            pool.append("tank")
        etype = random.choice(pool)
        self.enemies.append(Enemy(x, y, etype))

    def _enter_level_up(self):
        self.state = "LEVEL_UP"
        self.upgrade_choices = random.sample(settings.UPGRADE_POOL, 3)
        self.upgrade_rects = ui.compute_upgrade_rects()

    # --- draw ---
    def _draw(self):
        self.screen.fill(settings.BLACK)

        if self.state == "MENU":
            ui.draw_menu(self.screen)
            return

        # world rendered in all gameplay states
        self._draw_world()

        if self.state == "PAUSED":
            ui.draw_paused(self.screen)
        elif self.state == "LEVEL_UP":
            ui.draw_level_up(self.screen,
                             self.upgrade_choices,
                             self.upgrade_rects)
        elif self.state == "GAME_OVER":
            ui.draw_game_over(self.screen, self.score,
                              self.player.level, self.time)

    def _draw_world(self):
        if self.camera is None:
            return

        sx = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
        sy = random.uniform(-self.shake, self.shake) if self.shake > 0 else 0

        # background slice
        self.screen.blit(self.bg, (-self.camera.x + sx,
                                    -self.camera.y + sy))

        # particles
        for p in self.particles:
            p.draw(self.screen, self.camera, sx, sy)

        # projectiles
        for p in self.projectiles:
            p.draw(self.screen, self.camera, sx, sy)

        # enemies
        for e in self.enemies:
            e.draw(self.screen, self.camera, sx, sy)

        # player (skip if dead to hide body)
        if self.player and self.player.alive:
            self.player.draw(self.screen, self.camera, sx, sy)

        # HUD
        if self.player:
            ui.draw_hud(self.screen, self.player,
                        self.score, self.time)