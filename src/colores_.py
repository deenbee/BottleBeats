
class Colores:
    def __init__(self):
        self.g = (150, 150, 150)
        self.r = (210, 0, 0) 
        self.w = (255, 255, 255)
        self.bg = (0, 0, 0)
        self.gn = (0, 0, 0)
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