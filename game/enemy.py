"""Enemy variants with simple AI."""
import pygame
import math
import random
from . import settings
from .projectile import Projectile

_glow_cache = {}


def _glow(radius, color):
    key = (radius, color)
    if key not in _glow_cache:
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*color, 50), (radius, radius), radius)
        _glow_cache[key] = surf
    return _glow_cache[key]


class Enemy:
    def __init__(self, x, y, etype):
        s = settings.ENEMY_TYPES[etype]
        self.x, self.y = x, y
        self.etype = etype
        self.max_hp = s["hp"]
        self.hp = s["hp"]
        self.speed = s["speed"]
        self.damage = s["damage"]
        self.radius = s["radius"]
        self.xp = s["xp"]
        self.color = s["color"]
        self.alive = True
        self.hit_flash = 0.0
        self.shoot_timer = random.uniform(0.6, 1.6)
        self.wobble = random.uniform(0, math.tau)

    def update(self, dt, player, projectiles, world_w, world_h):
        if not self.alive:
            return
        if self.hit_flash > 0:
            self.hit_flash -= dt

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0.001:
            dx /= dist; dy /= dist

        if self.etype == "grunt":
            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt

        elif self.etype == "shooter":
            # keep distance
            if dist > 360:
                self.x += dx * self.speed * dt
                self.y += dy * self.speed * dt
            elif dist < 230:
                self.x -= dx * self.speed * dt
                self.y -= dy * self.speed * dt
            # shoot
            self.shoot_timer -= dt
            if self.shoot_timer <= 0 and dist < 520:
                self.shoot_timer = 1.7
                vx = dx * 420
                vy = dy * 420
                projectiles.append(
                    Projectile(self.x, self.y, vx, vy,
                               self.damage, "enemy",
                               self.color, radius=6, lifetime=1.8))

        elif self.etype == "tank":
            self.x += dx * self.speed * dt
            self.y += dy * self.speed * dt

        # clamp
        self.x = max(self.radius, min(world_w - self.radius, self.x))
        self.y = max(self.radius, min(world_h - self.radius, self.y))

    def take_damage(self, dmg):
        self.hp -= dmg
        self.hit_flash = 0.12
        if self.hp <= 0:
            self.alive = False

    def draw(self, surf, camera, shake_x=0, shake_y=0):
        sx, sy = camera.world_to_screen((self.x, self.y))
        sx += shake_x; sy += shake_y

        g = _glow(self.radius * 2, self.color)
        surf.blit(g, (sx - self.radius * 2, sy - self.radius * 2))

        col = settings.WHITE if self.hit_flash > 0 else self.color

        if self.etype == "grunt":
            pygame.draw.circle(surf, col, (int(sx), int(sy)), self.radius)
            pygame.draw.circle(surf, settings.WHITE,
                               (int(sx), int(sy)), self.radius, 2)
        elif self.etype == "shooter":
            r = self.radius
            pts = [(sx, sy - r), (sx + r, sy),
                   (sx, sy + r), (sx - r, sy)]
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.polygon(surf, settings.WHITE, pts, 2)
        elif self.etype == "tank":
            r = self.radius
            pygame.draw.rect(surf, col,
                             (sx - r, sy - r, r * 2, r * 2))
            pygame.draw.rect(surf, settings.WHITE,
                             (sx - r, sy - r, r * 2, r * 2), 2)

        # HP bar
        if self.hp < self.max_hp:
            bw = self.radius * 2
            bx = sx - self.radius
            by = sy - self.radius - 10
            pygame.draw.rect(surf, (70, 0, 0), (bx, by, bw, 4))
            ratio = self.hp / self.max_hp
            pygame.draw.rect(surf, (255, 70, 70),
                             (bx, by, bw * ratio, 4))