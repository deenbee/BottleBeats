from src.i18n import tr
import pygame
from src.jsncodes import guardar_btb_preset, cargar_btb_preset


def draw_lfo_envelope_btn(Pestania, screen, font_bold):
    if not Pestania.confirm_close and Pestania.lfo:    
        text = font_bold.render("LFOs ENV.", True, "black" if Pestania.lfo_envelope_btn else "white")  
        color = "red" if Pestania.lfo_envelope_btn else (54, 20, 0)
        pygame.draw.rect(screen, color, Pestania.LFO_ENV_B)
        screen.blit(text, (Pestania.LFO_ENV_B.x + 10, Pestania.LFO_ENV_B.y + 6))

def handle_lfo_envelope_btn(Pestania):
    if not Pestania.confirm_close and Pestania.lfo:
      
        pos = pygame.mouse.get_pos()
        if Pestania.LFO_ENV_B.collidepoint(pos):
            Pestania.lfo_envelope_btn = not Pestania.lfo_envelope_btn

class Tabs:

    def __init__(self, pygame, VISUAL_SCALE, Seq):
        
        self.title = "title"
        self.dynamic_fps = 10
               
        self.VISUAL_SCALE = VISUAL_SCALE
        self.Seq = Seq
        self.confirm_close = False  # Confirma si quiere salir de la aplicacion 

        self.about = False          # Activa la pestaña about
        self.settings = False       # Activa pestaña Settings
        self.mixer = False
        self.fx = False
        self.lfo = False
        self.lfo_envelope_btn = False
        self.synth = [False] * 2
        self.sequencer_1 = True
        self.sequencer_2 = False    # Activa para mostrar el segundo secuenciador
        self.song = False
        self.game = False
        self.tracker = False
        self.samples = False
        self.drums = False          # Pestaña Drum Synth
              
        self.is_full_screen = False

        GLOBALPOS_X = 10
        GLOBALPOS_Y = 32
        GLB_W = int(120 * self.VISUAL_SCALE)
        GLB_H = int(25 * self.VISUAL_SCALE)
        DIF_Y = 2
       
        self.BTN_ABOUT = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), int(GLOBALPOS_Y * self.VISUAL_SCALE), GLB_W, GLB_H)
        self.BTN_SET = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_ABOUT.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_MIXER = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SET.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_FX = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_MIXER.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_LFO = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_FX.y + GLB_H + DIF_Y, GLB_W, GLB_H)       
        self.BTN_SYN = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_LFO.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_SYN_2 = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SYN.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_DRUMS = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SYN_2.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_SQ_1 = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_DRUMS.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_SQ_2 = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SQ_1.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_TRAKER   =  pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SQ_2.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_SMP = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_TRAKER.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_SONG = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SMP.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        self.BTN_GAME = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), self.BTN_SONG.y + GLB_H + DIF_Y, GLB_W, GLB_H)
        # Led de indice sobre las Pestañas
        self.LED = pygame.Rect(self.BTN_SQ_1.x - 95, self.BTN_SQ_1.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)

        from config.variables import WINDOW_HEIGHT
        self.SAVE_BUTTON = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), int(WINDOW_HEIGHT - 61 * VISUAL_SCALE), GLB_W, int(40 * VISUAL_SCALE))
        self.LOAD_BUTTON = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), int(WINDOW_HEIGHT - 105 * VISUAL_SCALE), GLB_W, int(40 * VISUAL_SCALE))
        self.BNK_BUTTON = pygame.Rect(int(GLOBALPOS_X * self.VISUAL_SCALE), int(self.LOAD_BUTTON.y-(40 * VISUAL_SCALE)-3), GLB_W, int(40 * VISUAL_SCALE))


        self.LFO_ENV_B = pygame.Rect(int(562 * self.VISUAL_SCALE), int(572 * self.VISUAL_SCALE), int(85 * self.VISUAL_SCALE), int(30 * self.VISUAL_SCALE))

        self.btn_color = (30, 30, 30)
        self.text_color  = (255, 255, 255)

        self.led_on_color = (255, 0, 0)

        self.CLOSE_EVENT = pygame.USEREVENT
        self.active_close_ = False


    def draw(self, screen, Botones, Color):
        pygame.draw.rect(screen, self.btn_color, self.BTN_ABOUT)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SET)
        pygame.draw.rect(screen, self.btn_color, self.BTN_MIXER)
        pygame.draw.rect(screen, self.btn_color, self.BTN_FX)
        pygame.draw.rect(screen, self.btn_color, self.BTN_LFO)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SYN)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SYN_2)
        pygame.draw.rect(screen, self.btn_color, self.BTN_DRUMS)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SQ_1)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SQ_2)
        pygame.draw.rect(screen, self.btn_color, self.BTN_TRAKER)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SMP)
        pygame.draw.rect(screen, self.btn_color, self.BTN_SONG)
        pygame.draw.rect(screen, self.btn_color, self.BTN_GAME)
                
        pygame.draw.rect(screen, self.led_on_color, self.LED) # Led index       
        pygame.draw.rect(screen, Color.save_bk, self.SAVE_BUTTON)        
        pygame.draw.rect(screen, Color.load_bk, self.LOAD_BUTTON)
        color = "red" if Botones.active_bank == True else Color.bank_bk
        pygame.draw.rect(screen, color, self.BNK_BUTTON)

       

    def text(self, font, font_bold, Sound, Color):
        self.sett_text = font_bold.render(tr("Options"), True, self.text_color)
        self.about_text = font_bold.render(tr("About"), True, self.text_color)

        self.mixer_text = font_bold.render(tr("Mixer"), True, self.text_color)
        self.fx_text = font_bold.render(tr("FXs"), True, self.text_color)
        self.fx_lfos = font_bold.render("LFOs", True, self.text_color)
        self.syn_text = font_bold.render("Synth", True, self.text_color)
        self.syn_text_2 = font_bold.render("Synth 2", True, self.text_color)
        self.drums_text = font_bold.render("Drum Synth", True, self.text_color)
        self.seq_1_text = font_bold.render(tr("Sequencer 1"), True, self.text_color)
        self.seq_2_text = font_bold.render(tr("Sequencer 2"), True, self.text_color)
        self.tracker_text = font_bold.render("Tracker", True, self.text_color)
        self.smp_text = font_bold.render(tr("Samples"), True, self.text_color)
        self.song_text = font_bold.render(tr("Song"), True, self.text_color)
        self.game_text = font_bold.render(tr("Game"), True, self.text_color)
        self.save_text = font.render(tr("Save"), True, Color.save_txt)
        self.load_text = font.render(tr("Load"), True, Color.load_txt)
            
        self.bank_txt = ""    
        if Sound.bank == 0:
            self.bank_txt = font.render(tr("Bank") + ": 808", True, Color.bank_txt)
        if Sound.bank == 1:
            self.bank_txt = font.render(tr("Bank") + ": 909", True, Color.bank_txt)
        if Sound.bank == 2:
           self.bank_txt = font.render(tr("Bank") + ": C64", True, Color.bank_txt)

      


        
    def show(self, screen):       
        screen.blit(self.sett_text, (self.BTN_SET.x + 10, self. BTN_SET.y + 2))
        screen.blit(self.about_text, (self.BTN_ABOUT.x + 10, self.BTN_ABOUT.y + 2))

        screen.blit(self.mixer_text, (self.BTN_MIXER.x + 10, self.BTN_MIXER.y + 2))
        screen.blit(self.fx_text, (self.BTN_FX.x + 10, self.BTN_FX.y + 2))
        screen.blit(self.fx_lfos, (self.BTN_LFO.x + 10, self.BTN_LFO.y + 2))
        screen.blit(self.syn_text, (self.BTN_SYN.x + 10, self.BTN_SYN.y + 2))
        screen.blit(self.syn_text_2, (self.BTN_SYN_2.x + 10, self.BTN_SYN_2.y + 2))
        screen.blit(self.drums_text, (self.BTN_DRUMS.x + 10, self.BTN_DRUMS.y + 2))
        screen.blit(self.seq_1_text, (self.BTN_SQ_1.x + 10, self.BTN_SQ_1.y + 2))
        screen.blit(self.seq_2_text, (self.BTN_SQ_2.x + 10, self.BTN_SQ_2.y + 2))
        screen.blit(self.tracker_text, (self.BTN_TRAKER.x + 10, self.BTN_TRAKER.y + 2))
        screen.blit(self.smp_text, (self.BTN_SMP.x + 10, self.BTN_SMP.y + 2))
        screen.blit(self.song_text, (self.BTN_SONG.x + 10, self.BTN_SONG.y + 2))
        screen.blit(self.game_text, (self.BTN_GAME.x + 10, self.BTN_GAME.y + 2))

        
        screen.blit(self.bank_txt, (self.BNK_BUTTON.x + 10, self.BNK_BUTTON.y + 10))
        screen.blit(self.save_text, (self.SAVE_BUTTON.x + 10, self.SAVE_BUTTON.y + 10))
        screen.blit(self.load_text, (self.LOAD_BUTTON.x + 10, self.LOAD_BUTTON.y + 10))

        

    def confirm_clse(self, Seq, Botones):
        Seq.playing = False
        Seq.pulsador_stop = True
        Botones.write_mode = False               # Quita el modo de escritura
        Botones.color_write = Botones.off_color     # Quita el color de escritura
        Seq.s_idx = 0
        self.confirm_close = True
       
        
        
    def close(self, pos, running, Botones):
        
        if Botones.BTN_CLOSE_NO.collidepoint(pos) and self.confirm_close == True:
            self.active_close_ = True
            pygame.time.set_timer(self.CLOSE_EVENT, 150)
            return running
        if Botones.BTN_CLOSE_YES.collidepoint(pos) and self.confirm_close == True:
            return False
        return running
    
  
      

    def tab_selection(self):
        if self.sequencer_1 == True:
            self.LED = pygame.Rect(self.BTN_SQ_1.x - 5, self.BTN_SQ_1.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.sequencer_2 == True:
            self.LED = pygame.Rect(self.BTN_SQ_2.x - 5, self.BTN_SQ_2.y, 6* self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.settings == True:
            self.LED = pygame.Rect(self.BTN_SET.x - 5, self.BTN_SET.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.about == True:
            self.LED = pygame.Rect(self.BTN_ABOUT.x - 5, self.BTN_ABOUT.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.mixer == True:
            self.LED = pygame.Rect(self.BTN_MIXER.x - 5, self.BTN_MIXER.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.song == True:
            self.LED = pygame.Rect(self.BTN_SONG.x - 5, self.BTN_SONG.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.fx == True:
            self.LED = pygame.Rect(self.BTN_FX.x - 5, self.BTN_FX.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.synth[0] == True:
            self.LED = pygame.Rect(self.BTN_SYN.x - 5, self.BTN_SYN.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.synth[1] == True:
            self.LED = pygame.Rect(self.BTN_SYN_2.x - 5, self.BTN_SYN_2.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.lfo == True: 
            self.LED = pygame.Rect(self.BTN_LFO.x - 5, self.BTN_LFO.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.game == True: 
            self.LED = pygame.Rect(self.BTN_GAME.x - 5, self.BTN_GAME.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.tracker == True:
            self.LED = pygame.Rect(self.BTN_TRAKER.x - 5, self.BTN_TRAKER.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.samples == True:
            self.LED = pygame.Rect(self.BTN_SMP.x - 5, self.BTN_SMP.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)
        elif self.drums == True:
            self.LED = pygame.Rect(self.BTN_DRUMS.x - 5, self.BTN_DRUMS.y, 6 * self.VISUAL_SCALE, 25 * self.VISUAL_SCALE)

    def all_to_false(self):
        self.about = False
        self.settings = False
        self.synth[0] = False
        self.synth[1] = False
        self.sequencer_1 = False
        self.sequencer_2 = False
        self.mixer = False
        self.song = False
        self.fx = False
        self.lfo = False
        self.game = False
        self.tracker = False
        self.samples = False
        self.drums = False
       

    def sequencer1_on(self):
        self.all_to_false()
        self.dynamic_fps = 10
        self.sequencer_1 = True
       
    
    def tab_buttons_actions(self, pos, Botones, Color, Seq, Sound):
               
        if not Seq.playing:
            if self.BNK_BUTTON.collidepoint(pos):
                Botones.active_bank = True
                pygame.time.set_timer(Botones.BANK_EVENT, 150)
                if pygame.mouse.get_pressed()[0]:  # Clic izquierdo: aumentar banco
                    bank = min(2, Sound.bank + 1)
                    Sound.load_samples_banks(bank)
                elif pygame.mouse.get_pressed()[2]:  # Clic derecho: disminuir banco
                    bank = max(0, Sound.bank - 1)
                    Sound.load_samples_banks(bank)
            
            
            if self.SAVE_BUTTON.collidepoint(pos):
                Botones.active_save = True     
                guardar_btb_preset()              
                
            if self.LOAD_BUTTON.collidepoint(pos):               
                cargar_btb_preset()               
                Botones.skin_btn_check(Color.skin_selected)

        


        if self.BTN_ABOUT.collidepoint(pos):
            self.all_to_false()
            self.about = True
            self.dynamic_fps = 10
            

        if self.BTN_SET.collidepoint(pos):
            self.all_to_false()
            self.settings = True
            self.dynamic_fps = 10
            

        if self.BTN_MIXER.collidepoint(pos):
            self.all_to_false()
            self.mixer = True
            self.dynamic_fps = 30
            

        
        if self.BTN_SQ_1.collidepoint(pos):
            self.sequencer1_on()

        if self.BTN_SQ_2.collidepoint(pos):
            self.all_to_false()
            self.sequencer_2 = True
            self.dynamic_fps = 15
           

        if self.BTN_SONG.collidepoint(pos):
            self.all_to_false()
            self.song = True
            self.dynamic_fps = 10
          

        if self.BTN_FX.collidepoint(pos):
            self.all_to_false()
            self.fx = True
            self.dynamic_fps = 15
        

        if self.BTN_SYN.collidepoint(pos):
            self.all_to_false()
            self.synth[0] = True
            self.dynamic_fps = 30
            

        if self.BTN_SYN_2.collidepoint(pos):
            self.all_to_false()
            self.synth[1] = True
            self.dynamic_fps = 30
           

        if self.BTN_LFO.collidepoint(pos):
            self.all_to_false()
            self.lfo = True
            self.dynamic_fps = 60

        if self.BTN_GAME.collidepoint(pos):
            self.all_to_false()
            self.game = True
            self.dynamic_fps = 60
        
        if self.BTN_TRAKER.collidepoint(pos):
            self.all_to_false()
            self.tracker = True
            self.dynamic_fps = 10

        if self.BTN_SMP.collidepoint(pos):
            self.all_to_false()
            self.samples = True
            self.dynamic_fps = 10

        if self.BTN_DRUMS.collidepoint(pos):
            self.all_to_false()
            self.drums = True
            self.dynamic_fps = 30


    def print_tabs_info(self):
        print("Tabs status:")
        print("About ", self.about)
        print("Setting ", self.settings)
        print("Mixer ", self.mixer)
        print("FX ", self.fx)    
        print("Synth ", self.synth)
        print("Sequencer 1 ", self.sequencer_1)
        print("Sequencer 2 ", self.sequencer_2)
        print("Song ", self.song)
        print("LFOs ", self.lfo)
        print("Game ", self.game)
        print("Tracker ", self.tracker)
        
