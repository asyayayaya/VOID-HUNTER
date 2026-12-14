"""Smooth-follow camera clamped to world bounds."""

class Camera:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.x = 0
        self.y = 0
        self._ox = 0.0
        self._oy = 0.0

    def follow(self, target, world_w, world_h, dt):
        tx = target.x - self.width / 2
        ty = target.y - self.height / 2
        tx = max(0, min(world_w - self.width, tx))
        ty = max(0, min(world_h - self.height, ty))
        # exponential smoothing
        alpha = min(1.0, dt * 9.0)
        self._ox += (tx - self._ox) * alpha
        self._oy += (ty - self._oy) * alpha
        self.x = int(self._ox)
        self.y = int(self._oy)

    def world_to_screen(self, pos):
        return (pos[0] - self.x, pos[1] - self.y)

    def screen_to_world(self, pos):
        return (pos[0] + self.x, pos[1] + self.y)