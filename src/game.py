"""Bottle Beats mini-game.

Bottles drop to the beat of the song (one per triggered channel, capped) and
the player shoots them. Bottle types:
  classic  10 pts           wine    20 pts, tall and slow
  potion   30 pts, triple shot for a few seconds
  ice      15 pts, slows every bottle for a few seconds
  jug      50 pts, needs 3 hits
  gold    100 pts, rare and fast
  bomb     shooting it costs a life (let it fall!)
Hits in a row build a combo multiplier (up to x8); a good bottle that reaches
the floor breaks the combo. Every 400 points the level goes up and bottles fall
faster. Controls: drag the cannon with the mouse (or A/D, arrows); hold the
mouse button (or W / Up) to fire on every beat.
"""
import json
import math
import os
import random

import pygame

from src.i18n import tr

PX = 125
PY = 20
W = 360
H = 5

P_BK = pygame.Rect(PX, PY, W, W + 70)
P_SUP = pygame.Rect(PX, PY, W, H)
P_LEFT = pygame.Rect(PX, PY, H, W + 70)
P_RIGHT = pygame.Rect(PX + 360, PY, H, W + 70)
P_INF = pygame.Rect(PX, PY + 430, W + H, H)
FLOOR_Y = P_INF.y
BEST_FILE = "config/game.json"

MAX_BOTTLES = 14
TYPES = {
    #           points  chance  speed   size(w,h)   hits
    "classic": (10,     46,     1.00,   (19, 70),   1),
    "wine":    (20,     16,     0.75,   (17, 84),   1),
    "potion":  (30,      8,     0.95,   (30, 44),   1),
    "ice":     (15,      7,     0.90,   (22, 56),   1),
    "jug":     (50,      6,     0.60,   (36, 50),   3),
    "gold":    (100,     3,     1.70,   (17, 60),   1),
    "bomb":    (0,       9,     1.10,   (26, 46),   1),
}


def _draw_bottle_shape(kind, w, h, color):
    """Bottle drawn with plain shapes on a transparent surface (no image needed)."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    hi = tuple(min(255, c + 90) for c in color)
    if kind == "potion":                                   # round flask
        r = w // 2
        pygame.draw.rect(s, (200, 200, 210), (r - 4, 0, 8, h - 2 * r + 4))
        pygame.draw.rect(s, (140, 90, 50), (r - 5, 0, 10, 5))
        pygame.draw.circle(s, color, (r, h - r), r)
        pygame.draw.circle(s, hi, (r - r // 3, h - r - r // 3), max(2, r // 4))
    elif kind == "jug":                                    # wide jug with handle
        pygame.draw.rect(s, color, (4, 12, w - 8, h - 12), border_radius=8)
        pygame.draw.rect(s, color, (w // 2 - 5, 2, 10, 12))
        pygame.draw.arc(s, hi, (w - 14, 14, 14, 22), -1.6, 1.6, 3)
        pygame.draw.rect(s, (30, 30, 30), (8, h // 2, w - 16, 3))
    elif kind == "bomb":                                   # black bottle with fuse + skull mark
        pygame.draw.circle(s, (25, 25, 25), (w // 2, h - w // 2), w // 2)
        pygame.draw.rect(s, (25, 25, 25), (w // 2 - 4, 8, 8, h - w))
        pygame.draw.line(s, (200, 160, 60), (w // 2, 8), (w // 2 + 5, 0), 2)
        pygame.draw.circle(s, (255, 60, 0), (w // 2 + 5, 2), 2)
        c = (w // 2, h - w // 2)
        pygame.draw.circle(s, (230, 230, 230), c, 5)
        pygame.draw.circle(s, (25, 25, 25), (c[0] - 2, c[1] - 1), 1)
        pygame.draw.circle(s, (25, 25, 25), (c[0] + 2, c[1] - 1), 1)
    else:                                                  # classic / wine / ice / gold
        neck_w = max(4, w // 3)
        neck_h = h // 3 if kind != "wine" else h * 2 // 5
        body = pygame.Rect(0, neck_h + 4, w, h - neck_h - 4)
        pygame.draw.rect(s, color, body, border_radius=w // 3)
        pygame.draw.polygon(s, color, [(w // 2 - neck_w // 2, neck_h), (w // 2 + neck_w // 2, neck_h),
                                       (w - 1, neck_h + 8), (0, neck_h + 8)])
        pygame.draw.rect(s, color, (w // 2 - neck_w // 2, 3, neck_w, neck_h))
        pygame.draw.rect(s, (220, 220, 220) if kind != "gold" else (255, 240, 150),
                         (w // 2 - neck_w // 2 - 1, 0, neck_w + 2, 4))
        pygame.draw.rect(s, hi, (3, neck_h + 10, 2, body.height - 14))        # shine
        if kind in ("classic", "wine"):                                        # label
            pygame.draw.rect(s, (235, 225, 200), (1, body.y + body.height // 3, w - 2, body.height // 4))
        if kind == "ice":
            for k in range(3):
                y = body.y + 8 + k * (body.height - 14) // 3
                pygame.draw.line(s, (255, 255, 255), (w // 2 - 4, y), (w // 2 + 4, y + 4))
                pygame.draw.line(s, (255, 255, 255), (w // 2 + 4, y), (w // 2 - 4, y + 4))
    return s


COLORS = {
    "classic": None, "wine": (110, 0, 40), "potion": (150, 40, 220), "ice": (120, 210, 255),
    "jug": (160, 100, 50), "gold": (230, 180, 20), "bomb": (25, 25, 25),
}


class Point_:
    """Glass shard / spark particle."""

    def __init__(self, screen, x=None, y=None, color=None):
        self.screen = screen
        self.x = x if x is not None else random.randint(PX + H + 10, PX + 350)
        self.y = y if y is not None else random.randint(PY + H, PY + 30)
        self.speed_x = random.uniform(-2.5, 2.5)
        self.speed_y = random.uniform(-3.0, 0.5)
        self.t_limit = random.randint(20, 45)
        self.time = 0
        self.radius = random.randint(1, 3)
        self.color = color or (random.randint(80, 255), random.randint(80, 255), random.randint(80, 255))
        self.visible = True

    def draw_point(self):
        if not self.visible:
            return
        self.time += 1
        self.speed_y += 0.18
        self.x += self.speed_x
        self.y += self.speed_y
        pygame.draw.circle(self.screen, self.color, (self.x, self.y), self.radius)
        if (self.time >= self.t_limit or not (P_LEFT.right < self.x < P_RIGHT.x)
                or not (P_SUP.bottom < self.y < FLOOR_Y)):
            self.visible = False


class Bala:
    balas = []

    def __init__(self, x, y, speed=7, dx=0.0):
        self.x = x
        self.y = y
        self.dx = dx
        self.radius = 2
        self.speed = speed
        self.dead = False
        self.rect = pygame.Rect(self.x - 3, self.y - 3, 6, 6)
        self.time = 0

    def update(self):
        self.y -= self.speed
        self.x += self.dx
        self.rect = pygame.Rect(self.x - 3, self.y - 3, 6, 6)
        if self.y < PY + H or not (P_LEFT.right < self.x < P_RIGHT.x):
            self.dead = True

    def draw(self, screen):
        self.time += 1
        pygame.draw.line(screen, (255, 200, 0), (self.x, self.y), (self.x - self.dx * 2, self.y + 8), 2)
        pygame.draw.circle(screen, (255, 255, 160), (self.x, self.y), self.radius)
        if self.time < 6:
            pygame.draw.circle(screen, (255, 140, 0), (self.x, self.y + 6), 5 - self.time // 2)


class FloatText:
    items = []

    def __init__(self, text, x, y, color):
        self.text, self.x, self.y, self.color, self.time = text, x, y, color, 0


class Botella:
    count = 0
    base_image = None

    def __init__(self, screen, base_image, kind=None, level=1):
        self.surface = screen
        if Botella.base_image is None and base_image is not None:
            Botella.base_image = base_image
        self.kind = kind or "classic"
        pts, _, spd, (w, h), hits = TYPES[self.kind]
        self.scale = random.uniform(0.85, 1.1)
        self.width, self.height = int(w * self.scale), int(h * self.scale)
        self.points, self.hits = pts, hits
        self.x = random.uniform(P_LEFT.right + 6, P_RIGHT.x - self.width - 6)
        self.y = float(PY + H - self.height)
        self.vy = (0.9 + 0.25 * level) * spd * random.uniform(0.85, 1.15)
        self.vx = random.uniform(-0.4, 0.4)
        self.angulo = random.uniform(0, 360)
        self.spin = random.choice((-1, 1)) * random.uniform(0.5, 3.0) * (0.4 if self.kind == "jug" else 1)
        self.wobble = random.uniform(0, 6.28)
        color = COLORS[self.kind] or (random.randint(0, 200), random.randint(60, 255), random.randint(0, 200))
        self.color = color
        if self.kind == "classic" and Botella.base_image is not None:
            img = pygame.transform.scale(Botella.base_image, (self.width, self.height))
            self.image = self.tintar(img, color)
        else:
            self.image = _draw_bottle_shape(self.kind, self.width, self.height, color)
        self.visible = True
        self.flash = 0
        self.rect = self.image.get_rect()
        self.update_pos()

    def tintar(self, imagen, color):
        img = imagen.copy()
        img.fill(color + (0,), special_flags=pygame.BLEND_RGBA_ADD)
        return img

    def update_pos(self):
        rotated = pygame.transform.rotate(self.image, -self.angulo)
        self.rect = rotated.get_rect(center=(self.x + self.width / 2, self.y + self.height / 2))
        return rotated

    def hitbox(self):
        r = pygame.Rect(0, 0, max(self.width, 16), max(self.width, 16) + 8)
        r.center = self.rect.center
        return r

    def update(self, slow):
        k = 0.35 if slow else 1.0
        self.y += self.vy * k
        self.wobble += 0.08
        self.x += (self.vx + (math.sin(self.wobble) * 0.8 if self.kind == "potion" else 0)) * k
        self.x = max(P_LEFT.right + 2, min(P_RIGHT.x - self.width - 2, self.x))
        self.angulo = (self.angulo + self.spin * k) % 360

    def draw(self, screen):
        if not self.visible:
            return
        rotated = self.update_pos()
        if self.flash:
            self.flash -= 1
            rotated = rotated.copy()
            rotated.fill((120, 120, 120, 0), special_flags=pygame.BLEND_RGBA_ADD)
        if self.kind == "gold" or self.kind == "bomb":
            glow = (255, 220, 60) if self.kind == "gold" else (255, 40, 40)
            pygame.draw.circle(screen, tuple(c // 5 for c in glow), self.rect.center, max(self.width, 14))
        screen.blit(rotated, self.rect.topleft)
        if self.hits > 1:
            for i in range(self.hits):
                pygame.draw.rect(screen, (0, 255, 120), (self.rect.centerx - 9 + i * 7, self.rect.top - 6, 5, 3))


class Player_:

    def __init__(self, screen, Color, font):
        self.font = font
        self.screen = screen
        self.Color = Color
        self.H = 8
        self.W = 50
        self.y = int(PY + W + 30)
        self.clicked = False
        self.last_x = 0
        self.best = self._load_best()
        self.small = pygame.font.Font("assets/font/Perfect_DOS_VGA437.ttf", 10)
        self.reset()

    # --- state -------------------------------------------------------------
    def reset(self):
        self.x = PX + W / 2 - self.W / 2
        self.score = 0
        self.lives = 3
        self.level = 1
        self.combo = 0
        self.max_combo = 0
        self.triple = 0          # frames of triple shot
        self.slow = 0            # frames of slow motion
        self.shake = 0
        self.game_over = False
        self.last_step = -1
        self.bottles = []
        self.particles = []
        Bala.balas = []
        FloatText.items = []

    def _load_best(self):
        try:
            with open(BEST_FILE, encoding="utf-8") as f:
                return int(json.load(f).get("best", 0))
        except Exception:
            return 0

    def _save_best(self):
        try:
            tmp = BEST_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"best": self.best}, f)
            os.replace(tmp, BEST_FILE)
        except Exception:
            pass

    @property
    def mult(self):
        return min(8, 1 + self.combo // 5)

    # --- drawing -----------------------------------------------------------
    def position(self):
        self.INF = pygame.Rect(self.x, self.y + self.H, self.W, self.H)
        self.MID = pygame.Rect(self.INF.x + self.W * 0.17, self.y + 4, self.W * 0.7, self.H * 0.5)
        self.SUP = pygame.Rect(self.MID.x + self.W * 0.22, self.y - self.H + 8, self.W * 0.22, self.H * 0.5)

    def draw_player(self):
        self.position()
        col = (150, 40, 220) if self.triple else self.Color.game
        pygame.draw.rect(self.screen, col, self.SUP)
        pygame.draw.rect(self.screen, col, self.MID)
        pygame.draw.rect(self.screen, col, self.INF)
        self.draw_score()

    def draw_score(self):
        f, sm = self.font, self.small
        self.screen.blit(f.render(f"{tr('Score')}: {self.score}", True, (0, 255, 0)), (P_LEFT.x + 10, P_SUP.y + 8))
        best = sm.render(f"{tr('Best')}: {self.best}", True, (170, 170, 170))
        self.screen.blit(best, (P_RIGHT.x - best.get_width() - 8, P_SUP.y + 8))
        lvl = sm.render(f"{tr('Level ')}{self.level}", True, (170, 170, 170))
        self.screen.blit(lvl, (P_RIGHT.x - lvl.get_width() - 8, P_SUP.y + 20))
        for i in range(3):                                  # lives as small bottles
            col = (220, 40, 40) if i < self.lives else (60, 60, 60)
            x = P_LEFT.x + 12 + i * 12
            pygame.draw.rect(self.screen, col, (x, P_SUP.y + 30, 6, 10), border_radius=2)
            pygame.draw.rect(self.screen, col, (x + 2, P_SUP.y + 26, 2, 4))
        if self.mult > 1:
            self.screen.blit(f.render(f"Combo x{self.mult}", True, (255, 200, 0)), (P_LEFT.x + 60, P_SUP.y + 28))
        bar_y = P_SUP.y + 44
        if self.triple:
            pygame.draw.rect(self.screen, (150, 40, 220), (P_LEFT.x + 12, bar_y, self.triple // 3, 3))
        if self.slow:
            pygame.draw.rect(self.screen, (120, 210, 255), (P_LEFT.x + 12, bar_y + 5, self.slow // 3, 3))

    # --- input -------------------------------------------------------------
    def handle_events(self, event, Pestania):
        if Pestania.confirm_close or not Pestania.game:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and P_BK.collidepoint(event.pos):
            if self.game_over:
                self.reset()
                return
            self.clicked = True
            self.last_x = event.pos[0]
            self.x = event.pos[0] - self.W / 2
        elif event.type == pygame.MOUSEBUTTONUP:
            self.clicked = False
        elif event.type == pygame.MOUSEMOTION and self.clicked:
            self.x += event.pos[0] - self.last_x
            self.last_x = event.pos[0]
        self.clamp()

    def clamp(self):
        self.x = max(P_LEFT.right + 1, min(P_RIGHT.x - self.W - 1, self.x))

    def keyboard(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.x -= 6
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.x += 6
        self.clamp()
        return keys[pygame.K_w] or keys[pygame.K_UP]

    # --- game logic --------------------------------------------------------
    def fire(self):
        self.position()
        x, y = self.SUP.centerx, self.SUP.y
        Bala.balas.append(Bala(x, y))
        if self.triple:
            Bala.balas.append(Bala(x, y, dx=-1.6))
            Bala.balas.append(Bala(x, y, dx=1.6))

    def spawn(self, Seq):
        for ch in range(min(30, len(Seq.act_channs))):
            if not Seq.act_channs[ch]:
                continue
            Seq.act_channs[ch] = False
            if len(self.bottles) >= MAX_BOTTLES or random.random() > 0.55:
                continue
            kinds = list(TYPES)
            kind = random.choices(kinds, weights=[TYPES[k][1] + (2 * self.level if k == "bomb" else 0)
                                                  for k in kinds])[0]
            self.bottles.append(Botella(self.screen, None, kind, self.level))

    def burst(self, b, n=14):
        for _ in range(n):
            self.particles.append(Point_(self.screen, b.rect.centerx, b.rect.centery,
                                         tuple(min(255, c + random.randint(0, 80)) for c in b.color)))

    def hit(self, bala, b):
        bala.dead = True
        b.hits -= 1
        b.flash = 4
        if b.hits > 0:
            self.burst(b, 4)
            return
        b.visible = False
        self.burst(b, 22 if b.kind in ("jug", "gold", "bomb") else 14)
        if b.kind == "bomb":
            self.lives -= 1
            self.combo = 0
            self.shake = 14
            FloatText.items.append(FloatText("-1", b.rect.centerx, b.rect.centery, (255, 60, 60)))
            if self.lives <= 0:
                self.end()
            return
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        gained = b.points * self.mult
        self.score += gained
        if b.kind == "potion":
            self.triple = 300
        elif b.kind == "ice":
            self.slow = 240
        FloatText.items.append(FloatText(f"+{gained}", b.rect.centerx, b.rect.centery,
                                         (255, 220, 60) if b.kind == "gold" else (255, 255, 255)))
        self.level = 1 + self.score // 400

    def end(self):
        self.game_over = True
        self.clicked = False
        if self.score > self.best:
            self.best = self.score
            self._save_best()

    def update(self, Seq):
        if self.game_over:
            return
        wants_fire = self.keyboard() or self.clicked
        if Seq.playing:
            self.spawn(Seq)
            step = Seq.s_idx % 16
            if step != self.last_step:
                self.last_step = step
                if wants_fire and step % 2 == 0:       # fire on 8th notes, locked to the sequencer
                    self.fire()
        else:
            self.last_step = -1
        self.triple = max(0, self.triple - 1)
        self.slow = max(0, self.slow - 1)

        for b in self.bottles:
            b.update(self.slow > 0)
            if b.rect.top > FLOOR_Y:
                b.visible = False
                if b.kind not in ("bomb",):
                    self.combo = 0                     # a good bottle got away
        for bala in Bala.balas:
            bala.update()
            for b in self.bottles:
                # only bottles already inside the play area can be hit
                if (b.visible and not bala.dead and b.rect.centery > P_SUP.bottom + 40
                        and b.hitbox().colliderect(bala.rect)):
                    self.hit(bala, b)
        Bala.balas = [x for x in Bala.balas if not x.dead]
        self.bottles = [b for b in self.bottles if b.visible]
        self.particles = [p for p in self.particles if p.visible]

    def draw_world(self, screen):
        for b in self.bottles:
            b.draw(screen)
        for bala in Bala.balas:
            bala.draw(screen)
        for p in self.particles:
            p.draw_point()
        keep = []
        for t in FloatText.items:
            t.time += 1
            img = self.small.render(t.text, True, t.color)
            screen.blit(img, (t.x - img.get_width() // 2, t.y - t.time))
            if t.time < 35:
                keep.append(t)
        FloatText.items = keep


def draw_game(Pestania, screen, Color, Player, Seq, Botellas):
    if Pestania.confirm_close or not Pestania.game:
        return

    Player.update(Seq)
    ox = random.randint(-3, 3) if Player.shake else 0
    Player.shake = max(0, Player.shake - 1)
    bg = (20, 20, 34) if Player.slow else (20, 20, 20)
    if ox:                                # bomb hit: short red flash
        bg = (20 + Player.shake * 3, 12, 12)
    screen.set_clip(P_BK)                 # nothing of the game is drawn outside its box
    pygame.draw.rect(screen, bg, P_BK)
    # subtle floor line that pulses on the beat
    beat = Seq.playing and Seq.s_idx % 4 == 0
    pygame.draw.line(screen, (70, 70, 70) if beat else (40, 40, 40), (P_LEFT.right, FLOOR_Y - 2), (P_RIGHT.x, FLOOR_Y - 2))

    Player.draw_world(screen)
    Player.draw_player()

    if not Seq.playing and not Player.game_over:
        msg = Player.small.render(tr("Press Play: bottles fall to the beat"), True, (200, 200, 200))
        screen.blit(msg, (P_BK.centerx - msg.get_width() // 2, P_BK.centery - 30))
        hint = Player.small.render(tr("Drag or A/D to move - hold click or W to shoot"), True, (130, 130, 130))
        screen.blit(hint, (P_BK.centerx - hint.get_width() // 2, P_BK.centery - 14))
    if Player.game_over:
        over = Player.font.render(tr("Game over - click to restart"), True, (255, 80, 80))
        screen.blit(over, (P_BK.centerx - over.get_width() // 2, P_BK.centery - 30))
        info = Player.small.render(f"{tr('Score')}: {Player.score}   {tr('Best')}: {Player.best}   Combo: {Player.max_combo}",
                                   True, (220, 220, 220))
        screen.blit(info, (P_BK.centerx - info.get_width() // 2, P_BK.centery - 8))
    screen.set_clip(None)

    pygame.draw.rect(screen, Color.game, P_SUP)
    pygame.draw.rect(screen, Color.game, P_LEFT)
    pygame.draw.rect(screen, Color.game, P_RIGHT)
    pygame.draw.rect(screen, Color.game, P_INF)
