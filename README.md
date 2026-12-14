# VOID HUNTER

A 2D top-down roguelite action shooter built with **Python + Pygame**.
Survive endless waves of void-spawned aberrations, level up, and choose
powerful upgrades in a sci-fi fantasy arena.

![genre](https://img.shields.io/badge/genre-top--down%20shooter-blue)
![engine](https://img.shields.io/badge/engine-pygame-cyan)
![status](https://img.shields.io/badge/status-playable-success)

## Gameplay

- **Move**: `WASD` / Arrow keys
- **Aim**: Mouse
- **Shoot**: Left Click (hold for auto-fire)
- **Dash**: `Space` (brief invulnerability + speed burst)
- **Pause**: `Esc`
- **Restart**: `R` (on game over)

Enemies spawn from the arena edges and scale over time.
Every level-up offers **three random upgrades** — pick with `1` `2` `3` or click.

## Features

- Smooth-follow camera with screen shake
- 3 enemy archetypes (chaser, ranged, tank)
- Procedural sprites & glow (no external art assets)
- Dash with i-frames and cooldown
- XP / leveling with a roguelite upgrade pool
- Particle effects for hits and deaths
- HUD: HP, XP, level, dash status, score, timer
- Pause, level-up, and game-over states
- Arena-based difficulty scaling

## Installation

```bash
git clone https://github.com/<you>/void-hunter.git
cd void-hunter
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
python main.py