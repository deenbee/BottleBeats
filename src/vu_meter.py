"""Stereo VU meter drawn on the master fader line (Mixer tab).

The audio callback (Sonido.callback) stores the L/R peaks of the mix *before*
the limiter in Sound.meter_peak and the time of the last clip (mix > 1.0) in
Sound.meter_clip_t. Each UI frame reads and resets the peaks, then:
  - the bar falls smoothly (24 dB/s release),
  - a peak-hold segment stays 1.2 s,
  - the CLIP led stays red 1.5 s after a clip.
Scale -48 dB .. +6 dB; colours: green < -12 dB, yellow < -6 dB, orange < 0 dB, red >= 0 dB (clip).
"""
import math
import time

import pygame

DB_MIN, DB_MAX = -48.0, 6.0
RELEASE_DB_S = 24.0
HOLD_S = 1.2
CLIP_HOLD_S = 1.5
SEG_W, SEG_GAP = 2, 1

GREEN, YELLOW, ORANGE, RED = (0, 200, 70), (225, 215, 0), (255, 140, 0), (235, 20, 20)
DIM = {GREEN: (0, 45, 18), YELLOW: (50, 48, 0), ORANGE: (58, 32, 0), RED: (60, 8, 8)}


def _db(x):
    return 20.0 * math.log10(x) if x > 1e-6 else -120.0


def _color(db):
    if db >= 0.0:
        return RED
    if db >= -6.0:
        return ORANGE
    if db >= -12.0:
        return YELLOW
    return GREEN


class MasterMeter:
    def __init__(self):
        self.level = [DB_MIN - 1, DB_MIN - 1]    # displayed level (dB) L/R
        self.hold = [DB_MIN - 1, DB_MIN - 1]     # peak-hold (dB)
        self.hold_t = [0.0, 0.0]
        self.last = time.monotonic()

    def update(self, Sound):
        now = time.monotonic()
        dt = min(0.25, now - self.last)
        self.last = now
        peaks = getattr(Sound, "meter_peak", None) or [0.0, 0.0]
        for i in (0, 1):
            new = _db(peaks[i])
            self.level[i] = max(new, self.level[i] - RELEASE_DB_S * dt, DB_MIN - 1)
            if new >= self.hold[i]:
                self.hold[i], self.hold_t[i] = new, now
            elif now - self.hold_t[i] > HOLD_S:
                self.hold[i] = self.level[i]             # after the hold time it falls with the bar
        if peaks is getattr(Sound, "meter_peak", None):
            peaks[0] = peaks[1] = 0.0                # consumed by this frame
        return now - getattr(Sound, "meter_clip_t", -10.0) < CLIP_HOLD_S

    def draw(self, screen, font, x, y, width, Sound):
        """Two rows (L above the fader line, R below it) + CLIP led at the right."""
        clipped = self.update(Sound)
        n = max(1, (int(width) + SEG_GAP) // (SEG_W + SEG_GAP))
        for row, i in ((y - 6, 0), (y + 3, 1)):
            lit_to = (self.level[i] - DB_MIN) / (DB_MAX - DB_MIN) * n
            hold_seg = int((self.hold[i] - DB_MIN) / (DB_MAX - DB_MIN) * n)
            for k in range(n):
                db = DB_MIN + (k + 0.5) / n * (DB_MAX - DB_MIN)
                col = _color(db)
                on = k < lit_to or (k == hold_seg and self.hold[i] > DB_MIN)
                pygame.draw.rect(screen, col if on else DIM[col], (x + k * (SEG_W + SEG_GAP), row, SEG_W, 4))
        # 0 dB mark
        zx = x + int((0.0 - DB_MIN) / (DB_MAX - DB_MIN) * n) * (SEG_W + SEG_GAP) - 1
        pygame.draw.line(screen, (200, 200, 200), (zx, y - 8), (zx, y + 8))
        # CLIP led
        led = pygame.Rect(int(x + width) + 8, y - 6, 26, 13)
        pygame.draw.rect(screen, RED if clipped else (45, 10, 10), led, border_radius=2)
        txt = font.render("CLIP", True, (255, 255, 255) if clipped else (110, 60, 60))
        screen.blit(txt, txt.get_rect(center=led.center))


MASTER_METER = MasterMeter()
