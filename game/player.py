"""Player: movement, dash, shooting, leveling."""
import pygame
import math
from . import settings
from .projectile import Projectile

_glow_cache = {}


def _glow(radius, color):
    key = (radius, color)
    if key not in _glow_cache:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*color, 60), (radius, radius), radius)
        _glow_cache[key] = surf
    return _glow_cache[key]


class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.radius = settings.PLAYER_RADIUS
        self.max_hp = settings.PLAYER_MAX_HP
        self.hp = self.max_hp
        self.speed = settings.PLAYER_SPEED
        self.angle = 0.0

        # modifiers (mutated by upgrades)
        self.attack_speed = 1.0
        self.damage_mult = 1.0
        self.speed_mult = 1.0
        self.bullets_per_shot = 1
        self.spread = 0.35
        self.pierce = 0
        self.dash_cooldown_mult = 1.0

        # runtime timers
        self.fire_cd = 0.0
        self.dash_time = 0.0
        self.dash_cd = 0.0
        self.dash_dir = (1.0, 0.0)
        self.invuln = 0.0
        self.hit_flash = 0.0

        # xp / level
        self.xp = 0
        self.level = 1
        self.xp_to_next = 20

        self.alive = True

    # --- update ---
    def update(self, dt, keys, mouse_world, world_w, world_h):
        if not self.alive:
            return

        dx = dy = 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:   dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:  dx += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:     dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:   dy += 1

        if dx or dy:
            m = math.hypot(dx, dy)
            dx /= m; dy /= m

        if self.dash_time > 0:
            self.dash_time -= dt
            self.x += self.dash_dir[0] * settings.PLAYER_DASH_SPEED * dt
            self.y += self.dash_dir[1] * settings.PLAYER_DASH_SPEED * dt
            self.invuln = max(self.invuln, 0.06)
        else:
            spd = self.speed * self.speed_mult
            self.x += dx * spd * dt
            self.y += dy * spd * dt

        # clamp to arena
        self.x = max(self.radius, min(world_w - self.radius, self.x))
        self.y = max(self.radius, min(world_h - self.radius, self.y))

        # aim
        self.angle = math.atan2(mouse_world[1] - self.y,
                                mouse_world[0] - self.x)

        # timers
        if self.fire_cd > 0:      self.fire_cd -= dt
        if self.dash_cd > 0:      self.dash_cd -= dt
        if self.invuln > 0:       self.invuln -= dt
        if self.hit_flash > 0:    self.hit_flash -= dt

    # --- actions ---
    def try_dash(self):
        if self.dash_time <= 0 and self.dash_cd <= 0:
            self.dash_dir = (math.cos(self.angle), math.sin(self.angle))
            self.dash_time = settings.PLAYER_DASH_TIME
            self.dash_cd = settings.PLAYER_DASH_COOLDOWN * self.dash_cooldown_mult

    def try_shoot(self, projectiles):
        if self.fire_cd > 0 or not self.alive:
            return
        self.fire_cd = settings.PLAYER_FIRE_RATE / self.attack_speed
        n = self.bullets_per_shot
        base = self.angle
        for i in range(n):
            if n == 1:
                a = base
            else:
                offset = (i / (n - 1) - 0.5) * self.spread * (n - 1)
                a = base + offset
            mx = self.x + math.cos(a) * (self.radius + 6)
            my = self.y + math.sin(a) * (self.radius + 6)
            vx = math.cos(a) * settings.BULLET_SPEED
            vy = math.sin(a) * settings.BULLET_SPEED
            p = Projectile(mx, my, vx, vy,
                           settings.BULLET_DAMAGE * self.damage_mult,
                           "player", settings.CYAN, radius=5)
            p.pierce = self.pierce
            projectiles.append(p)

    def take_damage(self, dmg):
        if not self.alive or self.invuln > 0:
            return
        self.hp -= dmg
        self.invuln = settings.PLAYER_INVULN
        self.hit_flash = 0.2
        if self.hp <= 0:
            self.hp = 0
            self.alive = False

    # --- draw ---
    def draw(self, surf, camera, shake_x=0, shake_y=0):
        sx, sy = camera.world_to_screen((self.x, self.y))
        sx += shake_x; sy += shake_y

        # glow
        g = _glow(self.radius * 2, settings.CYAN)
        surf.blit(g, (sx - self.radius * 2, sy - self.radius * 2))

        # invuln flicker
        if self.invuln > 0 and int(self.invuln * 20) % 2 == 0:
            return

        body = settings.WHITE if self.hit_flash <= 0 else settings.RED
        pts = []
        for ang, dist in [(0, self.radius * 1.5),
                          (2.4, self.radius),
                          (-2.4, self.radius)]:
            a = self.angle + ang
            pts.append((sx + math.cos(a) * dist, sy + math.sin(a) * dist))
        pygame.draw.polygon(surf, body, pts)
        pygame.draw.polygon(surf, settings.CYAN, pts, 2)
        pygame.draw.circle(surf, settings.CYAN, (int(sx), int(sy)), 4)
        pygame.draw.circle(surf, settings.WHITE, (int(sx), int(sy)), 2)