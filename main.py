import pygame
import sys
import os
import threading

# Work from the folder the relative paths (assets/, config/, presets/) resolve against:
# the app folder (portable Windows / source), or a per-user data folder when the app is
# installed read-only (Linux AppImage, .deb, snap). See src/app_paths.py.
from src.app_paths import setup_working_dir, patch_portaudio_lookup
from src import display_
BASE_DIR = setup_working_dir()
patch_portaudio_lookup()

# Avoid crashes when printing non-ASCII text on consoles with a legacy code page (e.g. cp1252)
for _stream in (sys.stdout, sys.stderr):
    if _stream is not None and hasattr(_stream, "reconfigure"):
        _stream.reconfigure(errors="replace")

from config.variables import Bottle_SQ1, Bottle_SQ2, Samples_trk, Seq, Synth, Botones, Color, Pestania, Sound, Synth_2, screen, font, Patt, LFO_env, LFO_env2, LFO_env3, LFO_env4, Player, Tracks, Samples, lfos, Samples_msq2, STOP_BUTTON
from src.mixer import handle_mixer
from src.title_artist import draw_info, event_info, event_info_key
from src.engine import sequencer, update_sequencer, audio_engine_thread
from src.jsncodes import load_settings, save_settings, capture_preset_defaults
from src.handle import handle_input, restart_audio_stream, ready_to_play
from src.draw_ui import draw_ui
from src.audio import save_audio
from src.effects_ import handle_effects
from src.lfo_ import handle_all_lfos_drags, handle_all_lfos_clicks, lfo_check_mouse_up
from src.tracker import handle_tracker
from src.samples_banks_ import handle_samples_manager
from src.song import handle_song_patterns
from src.settings import handle_settings_click
from src.drum_synth import handle_drum_synth

c_frames = 0
# Comando shell para ejecutar el código según el driver del sonido
# sudo SDL_AUDIODRIVER=alsa AUDIODEV=hw:1,0 python3 v2b.py
load_settings(Color) # Load saved settings (Colors & Sound Card)
capture_preset_defaults()  # Estado inicial: valores por defecto para presets de versiones viejas

if not os.path.exists("presets"):
    os.makedirs("presets")

# Bucle principal
running = True
clock = pygame.time.Clock()

audio_thread = threading.Thread(target=audio_engine_thread, daemon=True)
audio_thread.start()

lock = threading.Lock()
threading.Thread(target=sequencer, args=(lock, update_sequencer), daemon=True).start()


while running:

    for event in pygame.event.get():
        Player.handle_events(event, Pestania)
        handle_mixer(event, Pestania, Botones, Bottle_SQ2, Seq, Sound)
        handle_effects(event, Pestania, Seq, Sound)        
        Bottle_SQ2.event_reset(event)
        Synth.event_reset(event)
        Synth_2.event_reset(event)
        LFO_env.handle_event(event, Pestania)
        LFO_env2.handle_event(event, Pestania)
        LFO_env3.handle_event(event, Pestania)
        LFO_env4.handle_event(event, Pestania)
        handle_tracker(event, Pestania, Tracks, Seq, Sound, Samples)
        handle_drum_synth(event, Pestania, pygame)
        
        
        # Verificar si alguno de los eventos personalizados se disparó
        for i, evt in enumerate(Seq.MIS_EVENTOS):
            if event.type == evt:
                Seq.active_ch[i] = False
                pygame.time.set_timer(evt, 0)  # Cancelar el timer
        
        if event.type == Botones.STOP_DELAY_EVENT and not Botones.ev_ready_to_play:
                Sound.stop(Synth)                                   # Para completamente el motor de audio
                pygame.time.set_timer(Botones.STOP_DELAY_EVENT, 0)  # desactiva el timer
                Botones.ev_ready_to_play = True                     # Vuelve a reactivar que esta listo para la proxima parada
        
   
        if event.type == Pestania.CLOSE_EVENT:
            #print("Prueba de error pestania sequencer vuelve al 1")
            Pestania.active_close_ = False
            Pestania.confirm_close = False
            #Pestania.sequencer1_on()
            pygame.time.set_timer(Pestania.CLOSE_EVENT, 0)
        
        if event.type == Botones.STOP_EVENT:
            #print("Prueba de error del boton stop")
            Botones.active_stop = False
            pygame.time.set_timer(Botones.STOP_EVENT, 0)

        
        if event.type == Botones.BANK_EVENT:
            Botones.active_bank = False
            pygame.time.set_timer(Botones.BANK_EVENT, 0)

       

        if event.type == pygame.QUIT:
            Pestania.confirm_clse(Seq, Botones) # Muesta mensaje de confirmacion

        elif event.type == pygame.MOUSEBUTTONDOWN:
            event_info(event.pos)
            Botones.stop_song_from_button(STOP_BUTTON, event.pos, pygame, Seq)      # Controla si se presiona el boton stop
            handle_settings_click(event.pos, pygame, Pestania, Botones, Sound, Color, Seq)
            Pestania.tab_buttons_actions(event.pos, Botones, Color, Seq, Sound) # Controla la accion de las pestañas
            Botones.copy_paste(event.pos, Synth, Synth_2, Patt, Seq, Bottle_SQ2)
            Botones.write_mode_button(event.pos, Seq)
            Botones.handle_pattern_numbers(event.pos, Seq)
            Botones.handle_patterns(event.pos, Seq)           
            handle_song_patterns(event.pos, Pestania, pygame, Seq)
            Bottle_SQ1.handle_global_clicks(event, pygame, Pestania, Seq, Sound, Patt)
            Bottle_SQ2.handle_global_sq2_click(Pestania, Seq, Patt, Sound)
            Synth.handle_global_mousebutton_click(pygame, Pestania, Seq, Sound, Patt, event.pos, lfos)
            Synth_2.handle_global_mousebutton_click(pygame, Pestania, Seq, Sound, Patt, event.pos, lfos)           
            handle_all_lfos_clicks(pygame, Pestania, lfos)
            handle_samples_manager(event.pos, Pestania, Samples_msq2, Samples_trk, Seq, Sound, Samples)
            running = Pestania.close(event.pos, running, Botones) # Si se confirma el cierre manda False para cerrar
            handle_input(event.pos, pygame)
        
        elif event.type == pygame.MOUSEMOTION:                    
            Bottle_SQ2.handle_global_sq2_drag(Pestania, Seq)
            Synth.handle_global_mousebutton_drag(pygame, Pestania, Seq)
            Synth_2.handle_global_mousebutton_drag(pygame, Pestania, Seq)            
            handle_all_lfos_drags(pygame, Pestania, lfos)
          

        elif event.type == pygame.MOUSEBUTTONUP:          
            Bottle_SQ2.reset_clicks_mouse_up(Pestania)
            Synth.handle_mouse_up()
            Synth_2.handle_mouse_up()            
            lfo_check_mouse_up(lfos)

        elif event.type == pygame.KEYDOWN:
            event_info_key(pygame, Pestania, event)
                  
            if event.key == pygame.K_SPACE and Seq.playing == False:
                if (Pestania.sequencer_1 or Pestania.sequencer_2 or Pestania.mixer or
                     Pestania.song or Pestania.synth[0] or Pestania.synth[1] or Pestania.tracker or Pestania.drums):
                    restart_audio_stream()
                    ready_to_play()
            elif event.key == pygame.K_SPACE and Seq.playing == True:
                Botones.stop_now(Seq, pygame)

            #print("Tecla presionada")
    
    screen.fill(Color.bg)
    
    Botones.reset_colors_copy_paste(pygame)               # Resetea los colores de los botones copy y paste
    Botones.reset_colors_flechas_song_position(pygame)
   
    draw_info(pygame, screen, font, Pestania)
    c_frames = draw_ui(c_frames)   
    #print("FPS ", Pestania.dynamic_fps)
    display_.present(pygame)    # 640x480 UI -> window (sharp zoom)
    pygame.display.flip()
    clock.tick(Pestania.dynamic_fps)
   
save_settings(Color)
save_audio(Sound.default_device, Sound.blocksize, Sound.latency)
pygame.quit()
sys.exit()