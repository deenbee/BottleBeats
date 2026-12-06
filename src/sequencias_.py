class Sequence:

    def __init__(self, pygame, S_LONG, Samples):
                
        self.SQ1_CHANNELS = 24
        #self.SQ2_CHANNELS = 4
        self.act_channs = [False] * 30 

        self.largo = len(Samples.wav_files)
        self.tempo = 100
        self.tpo_txt = str(self.tempo)  # tempo_text
        self.m_vol = 0.7           # master_volume: Volumen master
        self.m_opn = False # menu_open
        self.playing = False
        self.lstime = 0 # last_step_time
        
        self.s_idx = 0 # step_index global
        self.sq1_idx = 0
        self.sq2_idx = 0
        self.sy1_idx = 0
        self.sy2_idx = 0
        self.trk_idx = 0

        # Se usan para el draw y muestren el step correctamente activo
        self.disp_trk_idx = 0
        self.disp_sq1_idx = 0
        self.disp_sq2_idx = 0
        self.disp_sy1_idx = 0
        self.disp_sy2_idx = 0
        
        self.tpt = 1    # total_patt : Total numbers of patterns (máximo 32)
        self.apt = 1   # Active Song position (VARIABLE PRINCIPAL)
        self.act_chs = {} # Active channels
        self.s_mem = 1 # Selected_memory

        self.sq1_ch_vols = [0.9] * self.SQ1_CHANNELS      # Volumen por canal (0.0 a 1.0)
        self.sq1_pan = [0.0] * self.SQ1_CHANNELS          # Panorama por canal (-1.0 a 1.0)
      
        self.sq1_tones = [1.0] * self.SQ1_CHANNELS

        self.pattern_num = 1                 # Pattern seleccionada por los numeros del 1 al 32
        self.patt_state = [1] * S_LONG       # Segun la posicion de la cancion (variable apt), se inician todos en 1 porque no puede haber 0
        self.patt = 1                        # Pattern actual de 1 a 32
        
        self.pulsador_stop = False

        self.solo = [False] * self.largo
        self.ply_all = True
       
        NUM_EVENTOS = self.largo                 # Crear una lista de sefl.largo eventos únicos
        self.MIS_EVENTOS = [pygame.USEREVENT + i for i in range(1, NUM_EVENTOS + 1)]
        self.active_ch = [False] * NUM_EVENTOS   # Para controlar los canales activos
     

        self.reverb = [False] * self.largo
        self.rvb_filter = [250] * self.largo
        self.rvb_decay = [0.0] * self.largo
        self.rvb_mix = [0.05] * self.largo
        self.rvb_input = [0.25] * self.largo 
        self.selected_rvb = 0
        self.drag_rvb_input = [False] * self.largo
        self.drag_rvb_mix = [False] * self.largo
        self.drag_rvb_decay = [False] * self.largo
        self.drag_rvb_filter = [False] * self.largo
        self.last_mouse_y = 0
        

    def reset_all_steps(self):
        print("Reset all steps to 0")
        self.s_idx = 0
        self.sq1_idx = 0
        self.sq2_idx = 0
        self.sy1_idx = 0
        self.sy2_idx = 0
        self.trk_idx = 0
        self.disp_trk_idx = 0
        self.disp_sq1_idx = 0
        self.disp_sq2_idx = 0
        self.disp_sy1_idx = 0
        self.disp_sy2_idx = 0

    def advance_to_nextstep(self, current_time):
        self.lstime = current_time
        self.s_idx += 1
        self.sq1_idx += 1
        self.sq2_idx += 1
        self.sy1_idx += 1
        self.sy2_idx += 1
        self.trk_idx += 1