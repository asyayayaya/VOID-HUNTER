"""Simple particle system for hit / death effects."""
import pygame
import random
import math


class Particle:
    def __init__(self, x, y, color, speed_range=(60, 260)):
        self.x, self.y = x, y
        a = random.uniform(0, math.tau)
        s = random.uniform(*speed_range)
        self.vx = math.cos(a) * s
        self.vy = math.sin(a) * s
        self.color = color
        self.life = random.uniform(0.28, 0.55)
        self.max_life = self.life
        self.size = random.uniform(2.2, 4.5)
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.93
        self.vy *= 0.93
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def draw(self, surf, camera, shake_x=0, shake_y=0):
        sx, sy = camera.world_to_screen((self.x, self.y))
        ratio = self.life / self.max_life
        size = max(1, int(self.size * ratio))
        pygame.draw.circle(surf, self.color,
                           (int(sx + shake_x), int(sy + shake_y)), size)