import os
import pygame
import tkinter as tk
from tkinter import filedialog

class Samples_banks:
    
    def __init__(self):
                   
        # Ajustar base_path para apuntar al directorio raíz del proyecto
        #base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        base_path = os.path.dirname(os.path.abspath(__file__))

        # Lista de archivos WAV
        self.wav_files = [
            "assets/samples/808/Kick Basic.wav",
            "assets/samples/808/Kick Long.wav",
            "assets/samples/808/Kick Mid.wav",
            "assets/samples/808/Kick Short.wav",
            "assets/samples/808/Snare Mid.wav",
            "assets/samples/808/Snare Low.wav",
            "assets/samples/808/Snare High.wav",
            "assets/samples/808/Snare Bright.wav",
            "assets/samples/808/Rimshot.wav",
            "assets/samples/808/Open Hat Short.wav",
            "assets/samples/808/Open Hat Long.wav",
            "assets/samples/808/Hihat.wav",
            "assets/samples/808/Cymbal.wav",
            "assets/samples/808/Cowbell.wav",
            "assets/samples/808/Clap.wav",
            "assets/samples/808/Conga Mid.wav",
            "assets/samples/808/Conga Low.wav",
            "assets/samples/808/Conga High.wav",
            "assets/samples/808/Claves.wav",
            "assets/samples/808/Maracas.wav",
            "assets/samples/808/Tom Mid.wav",
            "assets/samples/808/Tom Low.wav",
            "assets/samples/808/Tom High.wav",
            "assets/samples/808/808.wav",
            "assets/samples/custom/ah.wav",
            "assets/samples/custom/kinder.wav",
            "assets/samples/custom/planet.wav",
            "assets/samples/custom/91.wav",
            "assets/samples/tracker/8-bit-hi-hat-soft.wav",
            "assets/samples/tracker/8-bit-snare.wav",
            "assets/samples/tracker/8bit_gameboy.wav",
            "assets/samples/tracker/8bit-power-up.wav",
            "assets/samples/tracker/activity.wav",
            "assets/samples/tracker/brutali-tea-kick.wav",
            "assets/samples/tracker/jeckkech_put.wav",
            "assets/samples/tracker/pacmac-bass.wav",
            "assets/samples/tracker/jungle_beat_1.wav",
            "assets/samples/tracker/jungle_loop.wav",
            "assets/samples/tracker/dolfeus.wav",
            "assets/samples/tracker/wavewire.wav",
        ]
        
        print("Existe fichero:", os.path.isfile("assets/samples/custom/Bass1.wav"))
        print("Directorio actual:", os.getcwd())


        self.T909 = [
            "assets/samples/909/bd01.wav",
            "assets/samples/909/bd02.wav",
            "assets/samples/909/bd03.wav",
            "assets/samples/909/bd04.wav",
            "assets/samples/909/bd05.wav",
            "assets/samples/909/bd06.wav",
            "assets/samples/909/cp01.wav",
            "assets/samples/909/cr01.wav",
            "assets/samples/909/cp02.wav",
            "assets/samples/909/cr02.wav",
            "assets/samples/909/rd01.wav",
            "assets/samples/909/rs01.wav",
            "assets/samples/909/hh01.wav",
            "assets/samples/909/rs02.wav",
            "assets/samples/909/rd03.wav",
            "assets/samples/909/hh02.wav",
            "assets/samples/909/rd04.wav",
            "assets/samples/909/mt03.wav",
            "assets/samples/909/sd01.wav",
            "assets/samples/909/oh01.wav",
            "assets/samples/909/sd02.wav",
            "assets/samples/909/oh02.wav",
            "assets/samples/909/mt01.wav",
            "assets/samples/909/mt02.wav",
            "assets/samples/custom/ah.wav",
            "assets/samples/custom/kinder.wav",
            "assets/samples/custom/planet.wav",
            "assets/samples/custom/91.wav",
            "assets/samples/tracker/8-bit-hi-hat-soft.wav",
            "assets/samples/tracker/8-bit-snare.wav",
            "assets/samples/tracker/8bit_gameboy.wav",
            "assets/samples/tracker/8bit-power-up.wav",
            "assets/samples/tracker/activity.wav",
            "assets/samples/tracker/brutali-tea-kick.wav",
            "assets/samples/tracker/jeckkech_put.wav",
            "assets/samples/tracker/pacmac-bass.wav",
            "assets/samples/tracker/jungle_beat_1.wav",
            "assets/samples/tracker/jungle_loop.wav",
            "assets/samples/tracker/dolfeus.wav",
            "assets/samples/tracker/wavewire.wav",
        ]

        self.C64 = [
            "assets/samples/c64/kick1.wav",
            "assets/samples/c64/clap.wav",
            "assets/samples/c64/kick2.wav",
            "assets/samples/c64/cowbell.wav",
            "assets/samples/c64/kick3.wav",
            "assets/samples/c64/hihat1.wav",
            "assets/samples/c64/kick4.wav",
            "assets/samples/c64/hihat2.wav",
            "assets/samples/c64/kick5.wav",
            "assets/samples/c64/snare1.wav",
            "assets/samples/c64/kick6.wav",
            "assets/samples/c64/snare2.wav",
            "assets/samples/c64/kick7.wav",
            "assets/samples/c64/snare3.wav",
            "assets/samples/c64/kick8.wav",
            "assets/samples/c64/snare4.wav",
            "assets/samples/808/Tom High.wav",
            "assets/samples/c64/snare6.wav",
            "assets/samples/808/Conga Low.wav",
            "assets/samples/c64/snare7.wav",
            "assets/samples/808/Hihat.wav",
            "assets/samples/c64/snare8.wav",
            "assets/samples/c64/tom1.wav",
            "assets/samples/c64/tom2.wav",
            "assets/samples/custom/ah.wav",
            "assets/samples/custom/kinder.wav",
            "assets/samples/custom/planet.wav",
            "assets/samples/custom/91.wav",
            "assets/samples/tracker/8-bit-hi-hat-soft.wav",
            "assets/samples/tracker/8-bit-snare.wav",
            "assets/samples/tracker/8bit_gameboy.wav",
            "assets/samples/tracker/8bit-power-up.wav",
            "assets/samples/tracker/activity.wav",
            "assets/samples/tracker/brutali-tea-kick.wav",
            "assets/samples/tracker/jeckkech_put.wav",
            "assets/samples/tracker/pacmac-bass.wav",
            "assets/samples/tracker/jungle_beat_1.wav",
            "assets/samples/tracker/jungle_loop.wav",
            "assets/samples/tracker/dolfeus.wav",
            "assets/samples/tracker/wavewire.wav",
        ]

        self.largo = len(self.wav_files)
        self.ir = [None] * self.largo
        self.ir_samplerate = [None] * self.largo


class Sample_manager:
    def __init__(self, screen, font, title: str, id, x, y):
        
        self.seq1_channels = 24
        self.seq2_channels = 4
        self.id = id
        self.x = x
        self.y = y
        self.title = title
        self.font = font
        self.screen = screen
        self.contador = 0
        self.act_color = False

        self.test = False
        self.cnt = 0

        self.btn_color = (40, 40, 40)
        self.TEST = pygame.Rect(x, y, 35, 18)
        self.BTN = pygame.Rect(x + 45, y, 25, 18)

    def load_sample(self):
        root = tk.Tk()
        root.withdraw()

        file_path = filedialog.askopenfilename(
            filetypes=[("WAV file", "*.wav")],
            title="Load sample"
        )

        root.destroy()

        if not file_path:
            print("❌ Carga cancelada")
            return None

        # Validación WAV real (cabecera RIFF)
        try:
            with open(file_path, "rb") as f:
                header = f.read(4)
                if header != b"RIFF":
                    print("⚠️ Archivo WAV no válido o corrupto.")
                    return None
        except Exception as e:
            print(f"⚠️ Error al leer el archivo: {e}")
            return None

        print(f"✅ Sample cargado desde: {file_path}")
        return file_path

    def draw_sample_info(self):
        if self.act_color:
            self.contador += 1

        if self.contador > 2:
            self.act_color = False
            self.contador = 0

        text = self.font.render(f"{self.title} {self.id}", True, "white")
        self.screen.blit(text, (self.x, self.y - 19))
        pygame.draw.rect(self.screen, self.btn_color if not self.act_color else "red", self.TEST)
        text = self.font.render("Play", True, "white")
        self.screen.blit(text, (self.TEST.x + 6, self.TEST.y + 5))    
        pygame.draw.rect(self.screen, self.btn_color, self.BTN)
        text = self.font.render("...", True, "white")
        self.screen.blit(text, (self.BTN.x + 6, self.BTN.y + 5)) 


    def handle_sample(self, pos, Seq, Sound, Samples):
        if self.BTN.collidepoint(pos):                       
            if self.title == "SQ2 Sample" and Sound.bank == 0:              
                Samples.wav_files[self.id + self.seq1_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
                return
            elif self.title == "SQ2 Sample" and Sound.bank == 1:              
                Samples.T909[self.id + self.seq1_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
                return
            elif self.title == "SQ2 Sample" and Sound.bank == 2:              
                Samples.C64[self.id + self.seq1_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
                return
            elif self.title == "TRK Sample" and Sound.bank == 0:
                Samples.wav_files[self.id + self.seq1_channels + self.seq2_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
                return
            elif self.title == "TRK Sample" and Sound.bank == 1:              
                Samples.T909[self.id + self.seq1_channels + self.seq2_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
            elif self.title == "TRK Sample" and Sound.bank == 2:              
                Samples.C64[self.id + self.seq1_channels + self.seq2_channels] = self.load_sample()
                Sound.load_samples_banks(Sound.bank)
                return
            
           

        if self.TEST.collidepoint(pos):
            from src.handle import restart_audio_stream, time
            #print("Test")          
            self.act_color = True
            self.test = True
            self.cnt = 0            
            if not Seq.playing and self.title == "SQ2 Sample":
                restart_audio_stream()
                time.sleep(0.003)            
                self.test, self.cnt = Sound.test_step(self.cnt, self.id + self.seq1_channels, 1, 1.0, 0.7 * Seq.m_vol, 0.0, Seq, Samples)
                return
            elif not Seq.playing and self.title == "TRK Sample":
                restart_audio_stream()
                time.sleep(0.003)           
                self.test, self.cnt = Sound.test_step(self.cnt, self.id + self.seq1_channels + self.seq2_channels, 1, 1.0, 0.7 * Seq.m_vol, 0.0, Seq, Samples)
                return



def draw_samples_manager(Pestania, sp_list, trk_smp):
    if not Pestania.samples or Pestania.confirm_close:
        return
    

    for spsq2 in sp_list:
        spsq2.draw_sample_info()
    
    for trk in trk_smp:
        trk.draw_sample_info()



def handle_samples_manager(pos, Pestania, sp_list, trk_smp, Seq, Sound, Samples):
    if not Pestania.samples or Pestania.confirm_close:
        return
    

    for spsq2 in sp_list:
        spsq2.handle_sample(pos, Seq, Sound, Samples)

    for trk in trk_smp:
        trk.handle_sample(pos, Seq, Sound, Samples)
