"""HUD, menu, level-up, pause, and game-over screens."""
import pygame
from . import settings

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        try:
            _fonts[key] = pygame.font.SysFont("consolas", size, bold=bold)
        except Exception:
            _fonts[key] = pygame.font.Font(None, size)
    return _fonts[key]


# ---------- HUD ----------
def draw_hud(surf, player, score, elapsed):
    # HP bar
    bx, by, bw, bh = 20, 20, 320, 26
    pygame.draw.rect(surf, (35, 35, 55), (bx, by, bw, bh))
    ratio = max(0, player.hp / player.max_hp)
    col = (255, 60, 60) if ratio > 0.3 else (255, 140, 60)
    pygame.draw.rect(surf, col, (bx, by, bw * ratio, bh))
    pygame.draw.rect(surf, settings.WHITE, (bx, by, bw, bh), 2)
    f = font(18)
    hp_t = f.render(f"{int(player.hp)}/{int(player.max_hp)}",
                    True, settings.WHITE)
    surf.blit(hp_t, (bx + 8, by + 3))

    # XP bar
    xy = by + bh + 6
    pygame.draw.rect(surf, (35, 35, 55), (bx, xy, bw, 10))
    xr = min(1.0, player.xp / player.xp_to_next)
    pygame.draw.rect(surf, settings.CYAN, (bx, xy, bw * xr, 10))
    pygame.draw.rect(surf, settings.WHITE, (bx, xy, bw, 10), 1)

    # level
    lvl_t = font(20, bold=True).render(f"LVL {player.level}",
                                       True, settings.CYAN)
    surf.blit(lvl_t, (bx + bw + 12, by))

    # dash status
    dy_ = xy + 20
    if player.dash_cd <= 0:
        dash_t = font(16, bold=True).render("DASH  [SPACE]",
                                            True, settings.CYAN)
    else:
        dash_t = font(16, bold=True).render("DASH  ...",
                                            True, settings.GRAY)
    surf.blit(dash_t, (bx, dy_))

    # score + time (top right)
    s_t = font(20, bold=True).render(f"SCORE  {score}",
                                     True, settings.WHITE)
    surf.blit(s_t, (settings.WIDTH - 240, 20))
    t_t = font(16).render(f"T+{int(elapsed)}s",
                          True, settings.GRAY)
    surf.blit(t_t, (settings.WIDTH - 240, 50))


# ---------- Menu ----------
def draw_menu(surf):
    surf.fill(settings.BLACK)
    _bg_flourish(surf)

    title = font(96, bold=True).render("VOID HUNTER",
                                       True, settings.CYAN)
    surf.blit(title, title.get_rect(center=(settings.WIDTH // 2, 240)))

    sub = font(22).render("A  ROGUELITE  ACTION  SHOOTER",
                          True, settings.MAGENTA)
    surf.blit(sub, sub.get_rect(center=(settings.WIDTH // 2, 320)))

    lines = [
        "WASD / Arrows   — Move",
        "Mouse           — Aim",
        "Left Click      — Shoot",
        "Space           — Dash",
        "ESC             — Pause",
    ]
    for i, line in enumerate(lines):
        t = font(20).render(line, True, settings.WHITE)
        surf.blit(t, t.get_rect(center=(settings.WIDTH // 2, 430 + i * 30)))

    prompt = font(28, bold=True).render("PRESS  [SPACE]  TO  START",
                                        True, settings.YELLOW)
    surf.blit(prompt, prompt.get_rect(
        center=(settings.WIDTH // 2, settings.HEIGHT - 90)))


def _bg_flourish(surf):
    """Subtle grid accent for menu screens."""
    step = 64
    for x in range(0, settings.WIDTH, step):
        pygame.draw.line(surf, settings.GRID,
                         (x, 0), (x, settings.HEIGHT))
    for y in range(0, settings.HEIGHT, step):
        pygame.draw.line(surf, settings.GRID,
                         (0, y), (settings.WIDTH, y))


# ---------- Pause ----------
def draw_paused(surf):
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT),
                             pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surf.blit(overlay, (0, 0))
    t = font(72, bold=True).render("PAUSED", True, settings.CYAN)
    surf.blit(t, t.get_rect(center=(settings.WIDTH // 2,
                                    settings.HEIGHT // 2)))
    s = font(22).render("[ESC]  Resume", True, settings.WHITE)
    surf.blit(s, s.get_rect(center=(settings.WIDTH // 2,
                                    settings.HEIGHT // 2 + 80)))


# ---------- Level up ----------
def compute_upgrade_rects():
    cw, ch = 300, 200
    gap = 30
    total = 3 * cw + 2 * gap
    x0 = (settings.WIDTH - total) // 2
    return [pygame.Rect(x0 + i * (cw + gap), 260, cw, ch)
            for i in range(3)]


def draw_level_up(surf, choices, rects):
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT),
                             pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    surf.blit(overlay, (0, 0))

    t = font(48, bold=True).render("LEVEL  UP!", True, settings.CYAN)
    surf.blit(t, t.get_rect(center=(settings.WIDTH // 2, 160)))

    sub = font(18).render("Choose an upgrade  [1]  [2]  [3]  or click",
                          True, settings.WHITE)
    surf.blit(sub, sub.get_rect(center=(settings.WIDTH // 2, 210)))

    for i, (ch, r) in enumerate(zip(choices, rects)):
        pygame.draw.rect(surf, settings.DARK, r, border_radius=10)
        pygame.draw.rect(surf, settings.CYAN, r, 3, border_radius=10)

        # index badge
        badge = font(22, bold=True).render(str(i + 1),
                                           True, settings.CYAN)
        surf.blit(badge, (r.x + 14, r.y + 12))

        # name
        name = font(26, bold=True).render(ch["name"],
                                          True, settings.WHITE)
        surf.blit(name, name.get_rect(
            center=(r.centerx, r.y + 80)))

        # desc
        desc = font(16).render(ch["desc"],
                               True, settings.MAGENTA)
        surf.blit(desc, desc.get_rect(
            center=(r.centerx, r.y + 130)))


# ---------- Game over ----------
def draw_game_over(surf, score, level, elapsed):
    overlay = pygame.Surface((settings.WIDTH, settings.HEIGHT),
                             pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    surf.blit(overlay, (0, 0))

    t = font(84, bold=True).render("YOU  DIED", True, settings.RED)
    surf.blit(t, t.get_rect(center=(settings.WIDTH // 2, 220)))

    stats = [
        f"SCORE       {score}",
        f"LEVEL       {level}",
        f"SURVIVED    {int(elapsed)}s",
    ]
    for i, line in enumerate(stats):
        st = font(28, bold=True).render(line, True, settings.WHITE)
        surf.blit(st, st.get_rect(
            center=(settings.WIDTH // 2, 380 + i * 46)))

    prompt = font(24, bold=True).render(
        "[R]  Retry          [SPACE]  Menu",
        True, settings.YELLOW)
    surf.blit(prompt, prompt.get_rect(
        center=(settings.WIDTH // 2, settings.HEIGHT - 100)))