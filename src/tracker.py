from src.i18n import tr
import pygame

STP_X = 115
STP_Y = 20
STP_SH = 14
IDX_X = STP_X - 2
IDX_Y = STP_Y - 2
IDX_W = 403
IDX_H = STP_SH


class Tracker:
    id_count = -1

    BT_MAX_ST = pygame.Rect(112, 4, 12, 9)
    mx = 0
    max_steps = [32] * 32
    play_all = True

    # No se usa pero para que no tire error la funcion lo dejamos  
    rand_enabled = [False] * 32

    def __init__(self):
        
        Tracker.id_count += 1
        self.id = Tracker.id_count
                 
        self.NOTAS = {
            # Octava -1 (una octava abajo)
            "C-1": 0.5,         # Do
            "C#-1": 0.529732,   # Do sostenido
            "D-1": 0.561231,    # Re
            "D#-1": 0.594604,   # Re sostenido
            "E-1": 0.629961,    # Mi
            "F-1": 0.667420,    # Fa
            "F#-1": 0.707107,   # Fa sostenido
            "G-1": 0.749154,    # Sol
            "G#-1": 0.793701,   # Sol sostenido
            "A-1": 0.840896,    # La
            "A#-1": 0.890899,   # La sostenido
            "B-1": 0.943874,    # Si
            
            # Octava 0 (base)
            "C": 1.0,           # Do
            "C#": 1.059463,     # Do sostenido
            "D": 1.122462,      # Re
            "D#": 1.189207,     # Re sostenido
            "E": 1.259921,      # Mi
            "F": 1.334840,      # Fa
            "F#": 1.414214,     # Fa sostenido
            "G": 1.498307,      # Sol
            "G#": 1.587401,     # Sol sostenido
            "A": 1.681793,      # La
            "A#": 1.781797,     # La sostenido
            "B": 1.887749,      # Si
            
            # Octava +1 (una octava arriba)
            "C+1": 2.0,         # Do
            "C#+1": 2.118926,   # Do sostenido
            "D+1": 2.244924,    # Re
            "D#+1": 2.378414,   # Re sostenido
            "E+1": 2.519842,    # Mi
            "F+1": 2.669680,    # Fa
            "F#+1": 2.828428,   # Fa sostenido
            "G+1": 2.996614,    # Sol
            "G#+1": 3.174802,   # Sol sostenido
            "A+1": 3.363586,    # La
            "A#+1": 3.563594,   # La sostenido
            "B+1": 3.775498    # Si
        }

        self.NOTAS = {k: 1.0 / v for k, v in self.NOTAS.items()}

        self.SMP_IDX = 28

        self.x = STP_X + 20
        self.y = STP_Y
        self.sp_x = 99
        self.chx = 0
        self.chy = 0
        self.sp0 = 12
        self.sp1 = 15
        self.sp2 = 23
        self.solo = False
        self.sample = [[0] * 32 for _ in range(32)]
        self.last_sample = 0
        self.active = [[False] * 32 for _ in range(32)]
        self.vol = [[0.9] * 32 for _ in range(32)]
        self.pan = [[0.0] * 32 for _ in range(32)]     
        self.note_index = [[12] * 32 for _ in range(32)]
        self.txtnt = [["C"] * 32 for _ in range(32)]
        self.notes_list = list(self.NOTAS.keys())
        self.note = [[0.9] * 32 for _ in range(32)]

    def positions(self, step):
        note_x = self.x - 2 + (self.sp_x)*self.id
        smp_x = note_x + self.sp1 + 9
        pan_x =  note_x + self.sp2 + 14
        vol_x = pan_x + self.sp2 + 4
        y = self.y + (STP_SH)*step

        return smp_x, note_x, pan_x, vol_x, y

        
    def check_tracker_channels(self, Tracks):
        if self.solo:
            Tracker.play_all = False
            return                     
            
        Tracker.play_all = True
        for trk in Tracks:
            if trk.solo:
                Tracker.play_all = False
                break

        #print("leng ", len(Tracks), " play all ", Tracker.play_all)

    def handle_solo(self, event, Tracks):
        if event.type == pygame.MOUSEBUTTONDOWN:   
            smp_x, _, _, _, _ = self.positions(0)
            if self.check_press_position(smp_x-10, STP_Y-16, 50, 12):
                self.solo = not self.solo                
                self.check_tracker_channels(Tracks)


    def draw_channel(self, font, screen, step, Seq, Color):     

        smp_x, note_x, pan_x, vol_x, y = self.positions(step)
        self.chx = smp_x-10
        self.chy = STP_Y-16
        color = "white" if not self.solo else (0, 255, 0)
        ch_ = font.render(f"{tr('Channel')} {self.id+1}", True, color)
        screen.blit(ch_, (self.chx, self.chy))
               
        if self.active[Seq.patt-1][step]:
            sample_ = font.render(f"{self.sample[Seq.patt-1][step]}", True, (255, 255, 0))
            screen.blit(sample_, (smp_x, y))
            note_ = font.render(f"{self.txtnt[Seq.patt-1][step]}", True, (255, 255, 255))
            screen.blit(note_, (note_x, y))
            pan_ = font.render(f"{self.pan[Seq.patt-1][step]:.1f}", True, (255, 0, 0))
            screen.blit(pan_, (pan_x, y))
            vol_ = font.render(f"{self.vol[Seq.patt-1][step]:.1f}", True, (0, 255, 0))
            screen.blit(vol_, (vol_x, y))
        else:
         
            sample_ = font.render(f".", True, (255, 255, 0))
            screen.blit(sample_, (smp_x, y))
           
    def redondear(self, num, dec=2):
        num = round(num, dec)
        return num

    def check_press_position(self, x, y, space, space_h=STP_SH):
        mx, my = pygame.mouse.get_pos()
        if mx >= x and mx <= x+space and my >= y and my <= y+space_h:
            return True

    def test_track(self, step, Seq, Sound, Samples):
        count = 0                   
        if not Seq.playing and self.active[Seq.patt-1][step] and count == 0:
            ch = self.sample[Seq.patt-1][step] + self.SMP_IDX
            tone = self.note[Seq.patt-1][step]
            pan = self.pan[Seq.patt-1][step]
            vol = self.vol[Seq.patt-1][step]
            _, count = Sound.test_step(count, ch, 1, tone, vol, pan, Seq, Samples)
            return

    def handle_channel(self, event, Seq, Sound, Samples):
        
        if event.type == pygame.MOUSEBUTTONUP:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            from src.handle import restart_audio_stream   

            if pygame.mouse.get_pressed()[0]:
                for step in range(Tracker.max_steps[Seq.patt-1]):
                    smp_x, note_x, pan_x, vol_x, y = self.positions(step)

                    if self.check_press_position(smp_x-2, y, self.sp0):                 
                        self.active[Seq.patt-1][step] = not self.active[Seq.patt-1][step]
                        self.sample[Seq.patt-1][step] = self.last_sample
                        restart_audio_stream()
                        self.test_track(step, Seq, Sound, Samples)
                        return
                    
                    if self.check_press_position(note_x, y, self.sp1):
                        if self.note_index[Seq.patt-1][step] < len(self.notes_list) - 1:
                            self.note_index[Seq.patt-1][step] += 1
                            index = self.note_index[Seq.patt-1][step]
                            current_note = self.notes_list[index]
                            self.txtnt[Seq.patt-1][step] = current_note
                            self.note[Seq.patt-1][step] = self.NOTAS[current_note]
                            restart_audio_stream()
                            self.test_track(step, Seq, Sound, Samples)
                            return
                            
                            #print("Note index ", index, "key", current_note, " note ", self.NOTAS[current_note])

                        
                    if self.check_press_position(pan_x, y, self.sp2):
                        if self.pan[Seq.patt-1][step] > -1.0:
                            self.pan[Seq.patt-1][step] -= 0.1
                            self.pan[Seq.patt-1][step] = self.redondear(self.pan[Seq.patt-1][step])
                            #print("Pan ", self.pan[Seq.patt-1][step])
                            return
                    
                    if self.check_press_position(vol_x, y, self.sp2):
                        if self.vol[Seq.patt-1][step] > 0.0:  
                            self.vol[Seq.patt-1][step] -= 0.1
                            self.vol[Seq.patt-1][step] = self.redondear(self.vol[Seq.patt-1][step])
                            #print("Vol ", self.vol[Seq.patt-1][step] )
                            return
                


            if pygame.mouse.get_pressed()[2]:
                from src.handle import restart_audio_stream   
                for step in range(Tracker.max_steps[Seq.patt-1]):
                    smp_x, note_x, pan_x, vol_x, y = self.positions(step)
                    if self.check_press_position(smp_x, y, self.sp0):
                        self.sample[Seq.patt-1][step] = (self.sample[Seq.patt-1][step] + 1) % 12
                        self.last_sample = self.sample[Seq.patt-1][step]
                        restart_audio_stream()
                        self.test_track(step, Seq, Sound, Samples)
                        #print("last sample ", self.last_sample)
                        return
                    
                    if self.check_press_position(note_x, y, self.sp1):
                        if self.note_index[Seq.patt-1][step] > 0:
                            self.note_index[Seq.patt-1][step] -= 1
                            index = self.note_index[Seq.patt-1][step]
                            current_note = self.notes_list[index]
                            self.txtnt[Seq.patt-1][step] = current_note
                            self.note[Seq.patt-1][step] = self.NOTAS[current_note]
                            restart_audio_stream()
                            self.test_track(step, Seq, Sound, Samples)
                            return
                    
                    if self.check_press_position(pan_x, y, self.sp2):
                        if self.pan[Seq.patt-1][step] < 1.0:
                            self.pan[Seq.patt-1][step] += 0.1
                            self.pan[Seq.patt-1][step] = self.redondear(self.pan[Seq.patt-1][step])
                            return

                    if self.check_press_position(vol_x, y, self.sp2):
                        if self.vol[Seq.patt-1][step] < 1.0:
                            self.vol[Seq.patt-1][step] += 0.1
                            self.vol[Seq.patt-1][step] = self.redondear(self.vol[Seq.patt-1][step])
                            return
            
    def draw_active_sound(self, screen, step, Seq, Color):
        pygame.draw.rect(screen, (54, 0, 0), (self.chx+60, self.chy+2, 7, 7))    
        if (self.active[Seq.patt-1][step] and Seq.playing) and (Tracker.play_all or self.solo):
            pygame.draw.rect(screen, Color.actstp_actindex, (self.chx+60, self.chy+2, 7, 7))           
        
        
                

def draw_tracker(Pestania, font, font2, screen, Seq, Tracks, Color):
    if not Pestania.tracker or Pestania.confirm_close:
        return
    
    pygame.draw.rect(screen, (40, 40, 40), (IDX_X-2, IDX_Y-2, IDX_W+2, (IDX_H*32)+2))

    pygame.draw.rect(screen, "red", Tracker.BT_MAX_ST)

    for step in range(Tracker.max_steps[Seq.patt-1]):
                    
        if step % 4 == 0:
            pygame.draw.rect(screen, (50, 50, 50), (IDX_X, IDX_Y + (STP_SH)*step, IDX_W, IDX_H))

        if step ==  Seq.disp_trk_idx:
            pygame.draw.rect(screen, (90, 60, 60), (IDX_X, IDX_Y + (STP_SH)*step, IDX_W, IDX_H))
            for trk in Tracks:
                trk.draw_active_sound(screen, step, Seq, Color)

        #print("Step ", Seq.trk_idx)
        stp_txt = font.render(f"{step+1:02}", True, (255, 255, 255))
        screen.blit(stp_txt, (STP_X, STP_Y + (STP_SH)*step))

        for trk in Tracks:
            trk.draw_channel(font2, screen, step, Seq, Color)




def handle_tracker(event, Pestania, Tracks, Seq, Sound, Samples):
    if not Pestania.tracker or Pestania.confirm_close:
        return
        

    for trk in Tracks:
        trk.handle_channel(event, Seq, Sound, Samples)
        trk.handle_solo(event, Tracks)
        

    if event.type == pygame.MOUSEBUTTONDOWN:
    
        pos = pygame.mouse.get_pos()
        if Tracker.BT_MAX_ST.collidepoint(pos):
            Tracker.mx = (Tracker.mx + 1) % 9
            if Tracker.mx == 0:
                Tracker.mx = 1
            Tracker.max_steps[Seq.patt-1] = 4 * Tracker.mx
            #print("Max steps ", Tracker.max_steps[Seq.patt-1], " mx ", Tracker.mx)
            return
