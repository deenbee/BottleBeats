"""Knob drawing styles shared by every knob in the app.

STYLE 0 Classic : filled circle + red dot (original look)
STYLE 1 Arc     : thin 270° track + value arc (Ableton-like)
STYLE 2 Line    : flat disc, thin ring and a pointer line (Bitwig-like)

Angles are screen degrees (0 = right, clockwise, like the rest of the code).
`start` is the angle of the knob's minimum, so the value arc grows from there
(for a bipolar knob such as pan, pass the centre angle).
The style is stored in config/settings.json ("knob").
"""
import math
import pygame

STYLES = ("Classic", "Arc", "Line")
STYLE = 0
SWEEP_START, SWEEP_END = 135.0, 405.0      # 270° sweep, bottom-left to bottom-right

TRACK = (70, 70, 70)
RING = (115, 115, 115)


def set_style(index):
    global STYLE
    STYLE = index if 0 <= index < len(STYLES) else 0
    return STYLE


def _arc_points(center, r, a0, a1):
    if a1 < a0:
        a0, a1 = a1, a0
    n = max(2, int(abs(a1 - a0) / 6) + 2)
    return [(center[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
             center[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def _norm(angle):
    """Bring an angle into the 135..495 window so arcs never wrap the wrong way."""
    while angle < SWEEP_START - 45:
        angle += 360
    while angle > SWEEP_END + 45:
        angle -= 360
    return angle


def knob_body(screen, center, radius, fill):
    if STYLE == 1:
        pygame.draw.circle(screen, (18, 18, 18), center, radius - 3)
        pygame.draw.lines(screen, TRACK, False, _arc_points(center, radius - 1, SWEEP_START, SWEEP_END), 2)
    elif STYLE == 2:
        pygame.draw.circle(screen, fill, center, radius - 1)
        pygame.draw.circle(screen, RING, center, radius - 1, 1)
    else:
        pygame.draw.circle(screen, fill, center, radius)


def knob_indicator(screen, center, radius, angle, color="red", start=None):
    if STYLE == 1:
        a = _norm(angle)
        s = SWEEP_START if start is None else _norm(start)
        if abs(a - s) > 1:
            pygame.draw.lines(screen, color, False, _arc_points(center, radius - 1, s, a), 2)
        x = center[0] + (radius - 6) * math.cos(math.radians(angle))
        y = center[1] + (radius - 6) * math.sin(math.radians(angle))
        pygame.draw.line(screen, (230, 230, 230), (center[0] + (radius - 10) * math.cos(math.radians(angle)),
                                                    center[1] + (radius - 10) * math.sin(math.radians(angle))), (x, y), 2)
    elif STYLE == 2:
        rad = math.radians(angle)
        x0, y0 = center[0] + radius * 0.2 * math.cos(rad), center[1] + radius * 0.2 * math.sin(rad)
        x1, y1 = center[0] + (radius - 2) * math.cos(rad), center[1] + (radius - 2) * math.sin(rad)
        pygame.draw.line(screen, color, (x0, y0), (x1, y1), 2)
    else:
        rad = math.radians(angle)
        x = center[0] + (radius - 6) * math.cos(rad)
        y = center[1] + (radius - 6) * math.sin(rad)
        pygame.draw.circle(screen, color, (int(x), int(y)), 2)


def draw_knob(screen, center, radius, angle, fill, color="red", start=None):
    knob_body(screen, center, radius, fill)
    knob_indicator(screen, center, radius, angle, color, start)
