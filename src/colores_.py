
class Colores:
    def __init__(self):
        self.g = (150, 150, 150)
        self.r = (210, 0, 0) 
        self.w = (255, 255, 255)
        self.bg = (0, 0, 0)
        self.gn = (0, 255, 0)            # led del step actual (lo fija la skin)
        self.y = (255, 255, 0)
        self.rand = (255, 100, 0)

        self.actstp_actindex = (255, 0, 0)
        self.inactive_steps = (150, 150, 150)
        self.vol_pan_ton_rect = "gray"
        self.vol_txt = "black"
        self.ton_txt = "black"
        self.pan_txt = "black"
        self.fx_color_text = "black"

        self.skin_selected = 0

        self.bk_knob = (0, 0, 0)
        self.semi_bk_knob = (45, 45, 45)

       
        # Fondo Botones PLAY, STOP, BANK, LOAD BANKS, SAVE BANKS
        GENERAL = (190, 190, 190)
        self.play_bk = GENERAL
        self.stop_bk = GENERAL
        self.bank_bk = GENERAL
        self.load_bk = GENERAL
        self.save_bk = GENERAL
        self.song_bk = GENERAL
        self.pattern_bk = GENERAL

        # Colores texto de botones PLAY, STOP, BANK, LOAD BANKS, SAVE BANKS
        GEN_TXT = "black"
        self.play_txt = GEN_TXT
        self.stop_txt = GEN_TXT
        self.load_txt = GEN_TXT
        self.save_txt = GEN_TXT
        self.mem_txt = GEN_TXT
        self.bank_txt = GEN_TXT

        # Colores botones de memorias
        self.memory_menu_bk = GENERAL
        self.memory_exist = "red"
        self.memory_empty = "black"

        # Colores para cada LFO
        self.lfo_colors = [
        (255, 0, 0),    # LFO 0
        (255, 190, 00), # LFO 1
        (0, 250, 0),    # LFO 2
        (150, 200, 10), # LFO 3
        (190, 200, 255),  # LFO 4
        (150, 250, 10), # LFO 5
        (50, 90, 255),  # LFO 6
        (255, 55, 255), # LFO 7
        ]

        self.game = (150, 150, 150)

# ── Skins ──────────────────────────────────────────────────────────
# steps   = color de los steps (Color.g)       idle  = steps inactivos (Color.inactive_steps)
# led     = led del step actual (Color.gn)     accent = textos/botones (Color.r)
# lines   = líneas (Color.w)                   knob_rect / knob_txt = cajas vol/pan/tono del Sequencer 1
SKINS = [
    {"name": "Classic",  "bg": (0, 0, 0),       "steps": (150, 150, 150), "idle": (150, 150, 150), "lines": (255, 255, 255), "led": (0, 255, 0),   "accent": (210, 0, 0),   "knob_rect": "gray",  "knob_txt": "black"},
    {"name": "Orange",   "bg": (255, 170, 85),  "steps": (80, 80, 80),    "idle": (40, 40, 40),    "lines": (255, 255, 255), "led": (0, 255, 0),   "accent": (210, 0, 0),   "knob_rect": "black", "knob_txt": "white"},
    {"name": "Lime",     "bg": (100, 175, 0),   "steps": (110, 110, 110), "idle": (50, 50, 50),    "lines": (255, 255, 255), "led": (255, 0, 0),   "accent": (210, 0, 0),   "knob_rect": "gray",  "knob_txt": "black"},
    {"name": "Graphite", "bg": (60, 60, 60),    "steps": (150, 150, 150), "idle": (150, 150, 150), "lines": (255, 255, 255), "led": (0, 255, 0),   "accent": (210, 0, 0),   "knob_rect": "gray",  "knob_txt": "black"},
    {"name": "Purple",   "bg": (76, 0, 153),    "steps": (150, 150, 150), "idle": (150, 150, 150), "lines": (255, 255, 255), "led": (255, 0, 0),   "accent": (210, 255, 0), "knob_rect": "gray",  "knob_txt": "black"},
    {"name": "Yellow",   "bg": (255, 229, 75),  "steps": (100, 100, 100), "idle": (30, 30, 30),    "lines": (0, 0, 0),       "led": (0, 255, 0),   "accent": (210, 0, 0),   "knob_rect": "black", "knob_txt": "white"},
    {"name": "Midnight", "bg": (16, 22, 48),    "steps": (110, 130, 185), "idle": (52, 62, 98),    "lines": (215, 225, 255), "led": (0, 225, 255), "accent": (255, 70, 120), "knob_rect": "gray",  "knob_txt": "black"},
    {"name": "Teal",     "bg": (0, 92, 92),     "steps": (125, 175, 170), "idle": (6, 38, 40),    "lines": (235, 255, 250), "led": (255, 205, 0), "accent": (255, 95, 30), "knob_rect": "black", "knob_txt": "white"},
    {"name": "Rose",     "bg": (118, 28, 62),   "steps": (205, 140, 165), "idle": (42, 8, 22),    "lines": (255, 235, 242), "led": (0, 255, 150), "accent": (255, 215, 0), "knob_rect": "black", "knob_txt": "white"},
]


def apply_skin(Color, index):
    """Aplica la skin `index` (0..len(SKINS)-1) a los colores de la app."""
    index = index if 0 <= index < len(SKINS) else 0
    sk = SKINS[index]
    Color.bg = sk["bg"]
    Color.g = sk["steps"]
    Color.inactive_steps = sk["idle"]
    Color.w = sk["lines"]
    Color.gn = sk["led"]
    Color.r = sk["accent"]
    Color.vol_pan_ton_rect = sk["knob_rect"]
    Color.vol_txt = Color.ton_txt = Color.pan_txt = sk["knob_txt"]
    Color.skin_selected = index
    return index
