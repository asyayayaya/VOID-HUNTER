"""Global configuration and tuning constants."""

# --- Display ---
WIDTH = 1280
HEIGHT = 720
FPS = 60
TITLE = "VOID HUNTER"

# --- Colors ---
BLACK = (8, 8, 18)
DARK = (18, 18, 34)
GRID = (26, 26, 46)
WHITE = (240, 240, 255)
CYAN = (0, 220, 255)
CYAN_DIM = (0, 120, 160)
MAGENTA = (255, 0, 200)
ORANGE = (255, 140, 0)
RED = (255, 60, 60)
GREEN = (60, 255, 120)
YELLOW = (255, 230, 80)
PURPLE = (160, 80, 255)
GRAY = (120, 120, 140)

# --- World ---
WORLD_SIZE = 2400

# --- Player ---
PLAYER_RADIUS = 16
PLAYER_SPEED = 320
PLAYER_MAX_HP = 100
PLAYER_DASH_SPEED = 950
PLAYER_DASH_TIME = 0.14
PLAYER_DASH_COOLDOWN = 0.9
PLAYER_FIRE_RATE = 0.14          # seconds between shots
PLAYER_INVULN = 0.45             # i-frames after hit
BULLET_SPEED = 900
BULLET_DAMAGE = 12

# --- Enemy stats ---
ENEMY_TYPES = {
    "grunt": {
        "hp": 28, "speed": 130, "damage": 12,
        "radius": 14, "xp": 10, "color": RED,
    },
    "shooter": {
        "hp": 42, "speed": 95, "damage": 14,
        "radius": 16, "xp": 22, "color": ORANGE,
    },
    "tank": {
        "hp": 130, "speed": 62, "damage": 24,
        "radius": 22, "xp": 45, "color": PURPLE,
    },
}

# --- Spawning / difficulty ---
MAX_ENEMIES = 90
SPAWN_START_INTERVAL = 1.4
SPAWN_MIN_INTERVAL = 0.28
SPAWN_INTERVAL_DECAY = 0.97      # multiplies each spawn

# unlock thresholds (seconds of play)
UNLOCK_SHOOTER = 14
UNLOCK_TANK = 45

# --- Upgrades ---
UPGRADE_POOL = [
    {"id": "dmg",   "name": "OVERCHARGE",  "desc": "+25% bullet damage"},
    {"id": "rate",  "name": "RAPID FIRE",  "desc": "+22% fire rate"},
    {"id": "spd",   "name": "SWIFT STEP",  "desc": "+15% move speed"},
    {"id": "hp",    "name": "VITALITY",    "desc": "+30 max HP, heal 30"},
    {"id": "multi", "name": "SCATTER",     "desc": "+1 projectile"},
    {"id": "pierce","name": "RAILSHOT",    "desc": "bullets pierce +1"},
    {"id": "dash",  "name": "PHASE DASH",  "desc": "-25% dash cooldown"},
]