from config.variables import S_LONG, Pestania, Botones, Sound, ABOUT_REC1, ABOUT_REC2, PLAY_S, Synth, Seq, PLAY_BUTTON, PATTERN_TOTAL, SETTING_BOX, TEMPO_BOX, MASTER_VOL_BOX
from src.tabs import handle_lfo_envelope_btn
import time


def restart_audio_stream():
    if not Seq.playing:
        if hasattr(Sound, 'stream') and Sound.stream is not None:
            Sound.stream.stop()
            Sound.stream.close()
            
        Sound.clean_sound_memory(Synth)
        time.sleep(0.01)  # 10ms de pausa
        Sound.start_stream(Pestania)

def prewarm_reverb_jobs():
    """(channel, tono) pairs the sequencers will trigger with reverb on."""
    from config.variables import Patt, Bottle_SQ2, Samples
    jobs = [(ch, Seq.sq1_tones[ch]) for ch in range(Patt.seq1_channels)]
    patt = max(Seq.patt - 1, 0)
    for ch in range(Patt.seq2_channels):
        for note in Bottle_SQ2.sq2_note[patt][ch]:
            jobs.append((ch + Patt.seq1_channels, note))
    Sound.prewarm_reverb(jobs, Seq, Samples)

def ready_to_play():
    try:
        prewarm_reverb_jobs()
    except Exception as e:
        print(f"Prewarm reverb: {e}")
    Seq.playing = True
    Botones.write_mode = False               # Quita el modo de escritura
    Botones.color_write = Botones.off_color  # Quita el color de escritura
    Botones.ev_ready_to_play = True          # Vuelve a reactivar que esta listo para la proxima parada    

def handle_input(pos, pygame):   
    handle_lfo_envelope_btn(Pestania)
           
    # Boton play funciona si dichas pestañas estan activas
    if (Pestania.sequencer_1 or Pestania.sequencer_2 or Pestania.mixer or
        Pestania.song or Pestania.synth[0] or Pestania.synth[1] or
        Pestania.fx or Pestania.lfo or Pestania.game or Pestania.tracker or Pestania.drums):

        if PLAY_BUTTON.collidepoint(pos):
            Botones.active_save = False
            restart_audio_stream()
            ready_to_play()

     
    if not Seq.playing:
        if PLAY_S.collidepoint(pos):
            Botones.play_song = not Botones.play_song
              
        
    if Pestania.about == True:
        from config.variables import ver
        if ver.handle_donate_click(pos):           # donate button: open PayPal, stay in About
            return
        if ABOUT_REC1.collidepoint(pos): # Para salir de about regresar al secuenciador 1
            Pestania.sequencer_1 = True
            Pestania.about = False

        if ABOUT_REC2.collidepoint(pos):  # Para salir de about regresar al secuenciador 1
            Pestania.sequencer_1 = True
            Pestania.about = False

     
               
    if Seq.playing == False:                 
        
        Botones.handle_botones_triangulo(pos, Pestania, Seq, pygame, S_LONG) # Si la secuencia esta detenida puede manejar los botones del triangulo
                 
        if PATTERN_TOTAL.collidepoint(pos):
            if pygame.mouse.get_pressed()[0]:
                Seq.tpt = min(S_LONG, Seq.tpt + 1)

                #Botones.update_pattern_state()
                if Seq.apt > Seq.tpt:
                    Seq.apt = Seq.tpt
                    
            elif pygame.mouse.get_pressed()[2]:
                #Botones.update_pattern_state()
                Seq.tpt = max(1, Seq.tpt - 1)
                if Seq.apt > Seq.tpt:
                    Seq.apt = Seq.tpt
                    
        if SETTING_BOX.collidepoint(pos):
            if pygame.mouse.get_pressed()[0]:
                print("")
            elif pygame.mouse.get_pressed()[2]:
                print("")
        
    
    if TEMPO_BOX.collidepoint(pos):
        if pygame.mouse.get_pressed()[0]:
            Seq.tempo = min(200, Seq.tempo + 2)
        elif pygame.mouse.get_pressed()[2]:
            Seq.tempo = max(20, Seq.tempo - 2)
        Seq.tpo_txt = str(Seq.tempo)
    if MASTER_VOL_BOX.collidepoint(pos):
        if pygame.mouse.get_pressed()[0]:
            Seq.m_vol = min(1.0, Seq.m_vol + 0.01)
        elif pygame.mouse.get_pressed()[2]:
            Seq.m_vol = max(0.0, Seq.m_vol - 0.01)