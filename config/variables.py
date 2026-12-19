import pygame
from src.samples_banks_ import Samples_banks, Sample_manager
from src.global_patterns import Main_patterns
from src.sequencias_ import Sequence
from src.botones_ import Buttons
from src.synth import Synthesizers
from src.colores_ import Colores
from src.tabs import Tabs
from src.sonido_ import Sonido
from src.ver_info_ import Ver_info
from src.bottle_seq2 import Sequencer_SQ2
from src.bottle_seq1 import Sequencer_SQ1
from src.lfo_envelope import LFOEnvelope
from src.game import Player_, Point_, Botella
from src.tracker import Tracker
from src.lfo_ import LFO

# Inicializar Pygame
pygame.init()
from config.font_ import font, font_small, font_bold, font_bold2, font_arial, font_arial2

# Configuración de la ventana
VISUAL_SCALE = 1 #0.77
WINDOW_WIDTH = int(640 * VISUAL_SCALE)# + 148
WINDOW_HEIGHT = int(480 * VISUAL_SCALE)# + 111
#print("Window W", WINDOW_WIDTH, " WINDOW_HEIGHT", WINDOW_HEIGHT)

from src import display_
screen = display_.open_window(pygame, (WINDOW_WIDTH, WINDOW_HEIGHT))   # 640x480 surface, scaled by the zoom

ver = Ver_info(screen, pygame, font_arial, font_arial2)
pygame.display.set_caption(f"Bottle Beats mini {ver.ver_}")

# Cargar el ícono
icono = pygame.image.load("assets/images/bottlebeats.png")
pygame.display.set_icon(icono)

game_bottle = pygame.image.load("assets/images/gb.png").convert_alpha()

VISUAL_SCALE = 0.77 # Cambia este valor para aumentar o disminuir tamaño de los elementos (ej: 0.77 default)
VISUAL_POS_X = - 4
VISUAL_SCALE_2 = VISUAL_SCALE * VISUAL_SCALE

S_LONG = 132  # Max of song positions
DRAW_X = int(340 * VISUAL_SCALE_2)
DRAW_X2 = DRAW_X + 5
STP_IDX_Y = int(- 160 + 750 * VISUAL_SCALE)

# Configuración de los pasos, volúmenes y paneo
STEP_WIDTH = int(20 * VISUAL_SCALE_2)
STEP_HEIGHT = int(25 * VISUAL_SCALE_2)
STEP_MARGIN = int(5 * VISUAL_SCALE_2)
COLOR_SIZE = int(20 * VISUAL_SCALE_2)
CHANNEL_HEIGHT = STEP_HEIGHT + STEP_MARGIN
CHANNEL_HEIGHT_2 = (CHANNEL_HEIGHT) * (VISUAL_SCALE * 6) 

# Tone, pan, vol sq1
TON_WIDTH = int(65 * VISUAL_SCALE_2)
TON_HEIGHT = int(20 * VISUAL_SCALE_2)
VOL_WIDTH = int(40 * VISUAL_SCALE_2)
VOL_HEIGHT = int(20 * VISUAL_SCALE_2)
PAN_WIDTH = int(60 * VISUAL_SCALE_2)
PAN_HEIGHT = int(20 * VISUAL_SCALE_2)

# Song position 
SP_WIDTH = int(25 * VISUAL_SCALE_2)
SP_HEIGHT = int(25 * VISUAL_SCALE_2)
SP_MARGIN = int(22 * VISUAL_SCALE_2)
SP_X = int(230 * VISUAL_SCALE_2)   # Pestania song , song position pattern text
SP_Y = int(105 * VISUAL_SCALE_2)  # Pestania song , song position pattern text

RB_X = int(35 * VISUAL_SCALE)
RB_Y = int(25 * VISUAL_SCALE)

FX_BOX_X = int(175 * VISUAL_SCALE)
FX_BOX_Y = int(45 * VISUAL_SCALE)
FX_BOX_W = int(400 * VISUAL_SCALE)
FX_BOX_H = int(150 * VISUAL_SCALE)

RB_CH_ONOFF_X = int(550 * VISUAL_SCALE)
RB_CH_ONOFF_Y = int(55 * VISUAL_SCALE)
RB_CH_W = int(15 * VISUAL_SCALE)
RB_CH_H = int(15 * VISUAL_SCALE)
RB_CH_IZQ_X = int(185 * VISUAL_SCALE)
RB_CH_IZQ_Y = int(55 * VISUAL_SCALE)
RB_CH_DER_X = int(205 * VISUAL_SCALE)
RB_CH_DER_Y = int(55 * VISUAL_SCALE)
RB_MIX_X = int(RB_CH_ONOFF_X * 0.96)
RB_MIX_Y = RB_CH_DER_Y * 2.4
RB_DECAY_X = RB_MIX_X * 0.8
RB_DECAY_Y = RB_MIX_Y
RB_INPUT_X = RB_MIX_X * 0.6
RB_INPUT_Y = RB_MIX_Y
RB_FILTER_X = RB_MIX_X * 0.4
RB_FILTER_Y = RB_MIX_Y

# Configuración de la ventana
WINDOW_WIDTH = int(640 * VISUAL_SCALE) + 148
WINDOW_HEIGHT = int(480 * VISUAL_SCALE) + 111


TEMPO_BOX = pygame.Rect(int(685 * VISUAL_SCALE), int(WINDOW_HEIGHT - 190 * VISUAL_SCALE), int(130 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
MASTER_VOL_BOX = pygame.Rect(int(685 * VISUAL_SCALE), int(WINDOW_HEIGHT - 140 * VISUAL_SCALE), int(130 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
PATTERN_BOX = pygame.Rect(int(VISUAL_POS_X + 690 * VISUAL_SCALE), int(40 * VISUAL_SCALE), int(130 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
PATTERN_TOTAL = pygame.Rect(int(VISUAL_POS_X + 690 * VISUAL_SCALE), int(85 * VISUAL_SCALE), int(130 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
SETTING_BOX = pygame.Rect(PATTERN_TOTAL.x, PATTERN_TOTAL.y + int(350 * VISUAL_SCALE), int(95 * VISUAL_SCALE), int(60 * VISUAL_SCALE))

# Botones y cuadros
PLAY_BUTTON = pygame.Rect(int(685 * VISUAL_SCALE), int(WINDOW_HEIGHT - 61 * VISUAL_SCALE), int(65 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
STOP_BUTTON = pygame.Rect(int(755 * VISUAL_SCALE), int(WINDOW_HEIGHT - 61 * VISUAL_SCALE), int(65 * VISUAL_SCALE), int(40 * VISUAL_SCALE))
PLAY_S = pygame.Rect(PLAY_BUTTON.x, PLAY_BUTTON.y - 16, PLAY_BUTTON.width + STOP_BUTTON.width + 4, int(16 * VISUAL_SCALE))

# Botones de los skins
COLOR_BTN_X = 175
COLOR_BTN_Y = 300
COLOR_BTN1 = pygame.Rect(COLOR_BTN_X + int(220 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 65 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN2 = pygame.Rect(COLOR_BTN_X + int(250 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 65 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN3 = pygame.Rect(COLOR_BTN_X + int(280 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 65 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN4 = pygame.Rect(COLOR_BTN_X + int(220 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 40 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN5 = pygame.Rect(COLOR_BTN_X + int(250 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 40 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN6 = pygame.Rect(COLOR_BTN_X + int(280 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 40 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN7 = pygame.Rect(COLOR_BTN_X + int(220 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 15 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN8 = pygame.Rect(COLOR_BTN_X + int(250 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 15 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
COLOR_BTN9 = pygame.Rect(COLOR_BTN_X + int(280 * VISUAL_SCALE) + int(22 * VISUAL_SCALE), int(COLOR_BTN_Y - 15 * VISUAL_SCALE), COLOR_SIZE, COLOR_SIZE)
SKIN_BTNS = [COLOR_BTN1, COLOR_BTN2, COLOR_BTN3, COLOR_BTN4, COLOR_BTN5, COLOR_BTN6, COLOR_BTN7, COLOR_BTN8, COLOR_BTN9]

MENU_WIDTH = int(95 * VISUAL_SCALE)
MENU_ITEM_HEIGHT = int(30 * VISUAL_SCALE)
MENU_ITEMS = 10  # 10 memorias (1 a 10)

# Settings soundcard, buffer, latency
SC_X1 = 190
SC_X2 = 230
SC_H = int(180 * VISUAL_SCALE)  # Altura de los botones
SC1 = pygame.Rect(int(SC_X1 * VISUAL_SCALE), SC_H, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))
SC2 = pygame.Rect(int(SC_X2 * VISUAL_SCALE), SC_H, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))
SC_BUF_H = int(280 * VISUAL_SCALE)
SC_BUFF1 = pygame.Rect(int(SC_X1 * VISUAL_SCALE), SC_BUF_H, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))
SC_BUFF2 = pygame.Rect(int(SC_X2 * VISUAL_SCALE), SC_BUF_H, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))
SC_LATT_Y = SC_BUF_H * 0.82
SC_LATT1 = pygame.Rect(int(SC_X1 * VISUAL_SCALE), SC_LATT_Y, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))
SC_LATT2 = pygame.Rect(int(SC_X2 * VISUAL_SCALE), SC_LATT_Y, int(20 * VISUAL_SCALE), int(20 * VISUAL_SCALE))

ABOUT_REC1 = pygame.Rect(50, 50, 500, 35)
ABOUT_REC2 = pygame.Rect(50, 85, 500, 350)

# Settings fullscreen and sound limit
FULL_X = COLOR_BTN_X - 60
FULL_Y = COLOR_BTN1.y
FULL_SCR = pygame.Rect(int(FULL_X + 45 * VISUAL_SCALE), int(FULL_Y * 1.2), COLOR_SIZE, COLOR_SIZE)
MAX_LIM =  pygame.Rect(int(FULL_X + 45 * VISUAL_SCALE), int(FULL_Y * 1.4), COLOR_SIZE, COLOR_SIZE)

# Settings panel: everything moved up together (the panel sat too low and ran past the bottom)
SETTINGS_DY = -40
for _r in (SC1, SC2, SC_BUFF1, SC_BUFF2, SC_LATT1, SC_LATT2, FULL_SCR, MAX_LIM, *SKIN_BTNS):
    _r.move_ip(0, SETTINGS_DY)
for _r in SKIN_BTNS:              # skins sit in the right half of the (wider) panel
    _r.move_ip(70, 0)

# Mixer
FADER_RECORRIDO = 0.7               # Porcentaje del recorrido total (por ejemplo, 60%)
DISTANCIA = 2.3                     # Distancia entre los faders superiores e inferiores
MX_SPACE = int(35 * VISUAL_SCALE)   # Espacio entre ellos
MX_LINE_W = int(3 * VISUAL_SCALE)
MX_LINE_H = int(140 * VISUAL_SCALE)
MX_LSEL_W = int(16 * VISUAL_SCALE)
MX_LSEL_H = int(12 * VISUAL_SCALE)
# Master slider
MASTER_LX = int(320 * VISUAL_SCALE)
MASTER_LY = int(70 * VISUAL_SCALE)
MASTER_LW = int(206 * VISUAL_SCALE)
MASTER_LH = int(2 * VISUAL_SCALE)
MASTER_SEL_W = MX_LSEL_H * 1.2
MASTER_SEL_H = MX_LSEL_W * 1.2

# Info de artista
S_TITLE = pygame.Rect(12, 4, 120 * VISUAL_SCALE, 20 * VISUAL_SCALE)

DRAW_REF_TRI = False # Referencia de los botones triangulos

# Variable para el nombre del preset
current_preset = "default_preset"

Game_points = [None] * 100
Botellas = [None] * 100

Color = Colores()
Samples = Samples_banks()
Patt = Main_patterns(Samples)
Seq = Sequence(pygame, S_LONG, Samples)
Pestania = Tabs(pygame, VISUAL_SCALE, Seq)
Sound = Sonido(Samples, MENU_ITEMS, Pestania)
from src.drum_synth import DRUMS
Sound.after_bank_load.append(lambda: DRUMS.apply_assignments(Sound))  # canales con Drum Synth

Spm_SQ2_0 = Sample_manager(screen, font, "SQ2 Sample", 0, 120, 50)
Spm_SQ2_1 = Sample_manager(screen, font, "SQ2 Sample", 1, 210, 50)
Spm_SQ2_2 = Sample_manager(screen, font, "SQ2 Sample", 2, 120, 100)
Spm_SQ2_3 = Sample_manager(screen, font, "SQ2 Sample", 3, 210, 100)

Samples_msq2 = [Spm_SQ2_0, Spm_SQ2_1, Spm_SQ2_2, Spm_SQ2_3]

Spm_TRK_0 = Sample_manager(screen, font, "TRK Sample", 0, 120, 180)
Spm_TRK_1 = Sample_manager(screen, font, "TRK Sample", 1, 210, 180)
Spm_TRK_2 = Sample_manager(screen, font, "TRK Sample", 2, 300, 180)
Spm_TRK_3 = Sample_manager(screen, font, "TRK Sample", 3, 120, 230)
Spm_TRK_4 = Sample_manager(screen, font, "TRK Sample", 4, 210, 230)
Spm_TRK_5 = Sample_manager(screen, font, "TRK Sample", 5, 300, 230)
Spm_TRK_6 = Sample_manager(screen, font, "TRK Sample", 6, 120, 280)
Spm_TRK_7 = Sample_manager(screen, font, "TRK Sample", 7, 210, 280)
Spm_TRK_8 = Sample_manager(screen, font, "TRK Sample", 8, 300, 280)
Spm_TRK_9 = Sample_manager(screen, font, "TRK Sample", 9, 120, 330)
Spm_TRK_10 = Sample_manager(screen, font, "TRK Sample", 10, 210, 330)
Spm_TRK_11 = Sample_manager(screen, font, "TRK Sample", 11, 300, 330)

Samples_trk =  [Spm_TRK_0, Spm_TRK_1, Spm_TRK_2, Spm_TRK_3, Spm_TRK_4, Spm_TRK_5, Spm_TRK_6, Spm_TRK_6, Spm_TRK_7, Spm_TRK_8, Spm_TRK_9, Spm_TRK_10, Spm_TRK_11]

LFOS_X = 150
LFO_DP_X = LFOS_X + 70
lfo_1 = LFO("lf1", "sine", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=35, depth_x=LFO_DP_X, depth_y=35)
lfo_2 = LFO("lf2", "sine", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=95, depth_x=LFO_DP_X, depth_y=95)
lfo_3 = LFO("lf3", "square", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=155, depth_x=LFO_DP_X, depth_y=155)
lfo_4 = LFO("lf4", "square", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=215, depth_x=LFO_DP_X, depth_y=215)
lfo_5 = LFO("lf5", "triangle", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=275, depth_x=LFO_DP_X, depth_y=275)
lfo_6 = LFO("lf6", "triangle", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=335, depth_x=LFO_DP_X, depth_y=335)
lfo_7 = LFO("lf7", "random", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=395, depth_x=LFO_DP_X, depth_y=395)
lfo_8 = LFO("lf8", "random", rate=1.0, depth=0.5, target=None, rate_x=LFOS_X, rate_y=455, depth_x=LFO_DP_X, depth_y=455)
# Lista de todos tus objetos LFO
lfos = [lfo_1, lfo_2, lfo_3, lfo_4, lfo_5, lfo_6, lfo_7, lfo_8]

Bottle_SQ1 = Sequencer_SQ1(screen, font, font_small, Samples)
Bottle_SQ2 = Sequencer_SQ2(Samples, pygame, screen, font_small, font, font_bold2, Color, VISUAL_SCALE, STEP_WIDTH, STEP_MARGIN, CHANNEL_HEIGHT_2, DRAW_X, STEP_HEIGHT, WINDOW_WIDTH, lfos)
Synth = Synthesizers(pygame, VISUAL_SCALE, STP_IDX_Y, Sound)
Synth_2 = Synthesizers(pygame, VISUAL_SCALE, STP_IDX_Y, Sound)
Botones = Buttons(pygame, Samples, VISUAL_SCALE, VISUAL_POS_X, WINDOW_WIDTH, WINDOW_HEIGHT)

Track_0 = Tracker()
Track_1 = Tracker()
Track_2 = Tracker()
Track_3 = Tracker()
Tracks = [Track_0, Track_1, Track_2, Track_3]
 
LFO_ENV_X = 115
LFO_env = LFOEnvelope(pygame, screen, LFO_ENV_X, 20, 300, 100)
LFO_env2 = LFOEnvelope(pygame, screen, LFO_ENV_X, 135, 300, 100)
LFO_env3 = LFOEnvelope(pygame, screen, LFO_ENV_X, 250, 300, 100)
LFO_env4 = LFOEnvelope(pygame, screen, LFO_ENV_X, 365, 300, 100)

lfo_envs = [LFO_env, LFO_env2, LFO_env3, LFO_env4]

Player = Player_(screen, Color, font_bold2)

for pts in range (100):
    Game_points[pts] = Point_(screen)


for bt in range(100):
    Botellas[bt] = Botella(screen, game_bottle)
