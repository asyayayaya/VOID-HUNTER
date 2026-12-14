"""Bullets for both player and enemies."""
import pygame
import math


class Projectile:
    def __init__(self, x, y, vx, vy, damage, owner, color,
                 radius=5, lifetime=2.2):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.damage = damage
        self.owner = owner           # "player" | "enemy"
        self.color = color
        self.radius = radius
        self.lifetime = lifetime
        self.alive = True
        self.pierce = 0
        self.trail = []

    def update(self, dt, world_w, world_h):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 7:
            self.trail.pop(0)
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.alive = False
        if self.x < 0 or self.x > world_w or self.y < 0 or self.y > world_h:
            self.alive = False

    def draw(self, surf, camera, shake_x=0, shake_y=0):
        n = len(self.trail)
        for i, (tx, ty) in enumerate(self.trail):
            ratio = (i + 1) / (n + 1)
            r = max(1, int(self.radius * ratio))
            sx, sy = camera.world_to_screen((tx, ty))
            pygame.draw.circle(surf, self.color,
                               (int(sx + shake_x), int(sy + shake_y)), r)
        sx, sy = camera.world_to_screen((self.x, self.y))
        sx += shake_x; sy += shake_y
        pygame.draw.circle(surf, self.color, (int(sx), int(sy)), self.radius)
        pygame.draw.circle(surf, WHITE_INNER, (int(sx), int(sy)),
                           max(1, self.radius - 2))


WHITE_INNER = (255, 255, 255)