"""Fader drawing styles shared by every slider in the app.

STYLE 0 Classic : grey track + white cap with a black line (original look)
STYLE 1 Slim    : hairline track, value filled from the bottom, thin flat cap
STYLE 2 Pill    : rounded dark groove, coloured fill and a rounded cap
The style is stored in config/settings.json ("fader").
Every call site keeps its own geometry: fader_track() gets the original track
rect and fader_cap() the original cap rect, so hit-testing is unchanged.
"""
import pygame

STYLES = ("Classic", "Slim", "Pill")
STYLE = 0
FILL = (210, 40, 40)


def set_style(index):
    global STYLE
    STYLE = index if 0 <= index < len(STYLES) else 0
    return STYLE


def _rect(r):
    return pygame.Rect(r) if not isinstance(r, pygame.Rect) else r


def fader_track(screen, color, rect):
    """Draws the track and returns it (pass it on to fader_cap)."""
    r = _rect(rect)
    vertical = r.height >= r.width
    if STYLE == 1:
        line = pygame.Rect(0, 0, 2, r.height) if vertical else pygame.Rect(0, 0, r.width, 2)
        line.center = r.center
        pygame.draw.rect(screen, (70, 70, 70), line)
    elif STYLE == 2:
        groove = pygame.Rect(0, 0, 6, r.height + 6) if vertical else pygame.Rect(0, 0, r.width + 6, 6)
        groove.center = r.center
        pygame.draw.rect(screen, (28, 28, 28), groove, border_radius=3)
        pygame.draw.rect(screen, (75, 75, 75), groove, 1, border_radius=3)
    else:
        pygame.draw.rect(screen, color, r)
    return r


def fader_cap(screen, color, rect, track=None):
    cap = _rect(rect)
    if STYLE == 0 or track is None:
        pygame.draw.rect(screen, color, cap)
        if cap.height >= cap.width:                         # horizontal fader (master): vertical cap line
            pygame.draw.rect(screen, "black", (cap.x + 7, cap.y, 2, cap.height))
        else:
            pygame.draw.rect(screen, "black", (cap.x, cap.y + 3, cap.width, 2))
        return
    track = _rect(track)
    vertical = track.height >= track.width
    accent = color if color not in ("white", (255, 255, 255), "White") else FILL
    if vertical:
        cy = cap.centery
        fill = pygame.Rect(track.centerx - (1 if STYLE == 1 else 2), cy, 2 if STYLE == 1 else 4, max(0, track.bottom - cy))
    else:
        cx = cap.centerx
        fill = pygame.Rect(track.x, track.centery - (1 if STYLE == 1 else 2), max(0, cx - track.x), 2 if STYLE == 1 else 4)
    if STYLE == 1:
        pygame.draw.rect(screen, accent, fill)
        if vertical:
            c = pygame.Rect(0, 0, max(10, cap.width - 2), 3)
        else:
            c = pygame.Rect(0, 0, 3, max(10, cap.height - 2))
        c.center = cap.center
        pygame.draw.rect(screen, (235, 235, 235), c)
    else:
        pygame.draw.rect(screen, accent, fill, border_radius=2)
        if vertical:
            c = pygame.Rect(0, 0, max(12, cap.width - 2), 9)
        else:
            c = pygame.Rect(0, 0, 9, max(12, cap.height - 2))
        c.center = cap.center
        pygame.draw.rect(screen, (45, 45, 45), c, border_radius=4)
        pygame.draw.rect(screen, (200, 200, 200), c, 1, border_radius=4)
        if vertical:
            pygame.draw.line(screen, accent, (c.x + 3, c.centery), (c.right - 4, c.centery))
        else:
            pygame.draw.line(screen, accent, (c.centerx, c.y + 3), (c.centerx, c.bottom - 4))
