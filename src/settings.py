from src.i18n import tr
import sounddevice as sd
from src.colores_ import SKINS, apply_skin
from src import i18n
from src.i18n import tr


def save_settings(Color):
    from src.jsncodes import save_settings as _save
    try:
        _save(Color)
    except Exception as e:
        print(f"No se pudo guardar settings: {e}")


import pygame as _pg
# Panel 378 px wide (was 292): uses the free space up to the right column; the right-hand
# controls (skins, fader and knob styles) move right with it.
SETTINGS_W = 378
SETTINGS_DX = 70
LANG_BTNS = [("en", _pg.Rect(146, 352, 58, 18)), ("es", _pg.Rect(210, 352, 58, 18))]
KNOB_BTNS = [(i, _pg.Rect(300 + SETTINGS_DX + i * 42, 344, 36, 36)) for i in range(3)]
FADER_BTNS = [(i, _pg.Rect(300 + SETTINGS_DX + i * 42, 290, 36, 36)) for i in range(3)]
ZOOM_BTNS = [(i, _pg.Rect(146 + i * 44, 400, 40, 18)) for i in range(3)]


def draw_zoom_buttons(screen, pygame, font, font_bold):
    from src import display_
    screen.blit(font.render(tr("Window zoom"), True, "white"), (ZOOM_BTNS[0][1].x, ZOOM_BTNS[0][1].y - 16))
    top = display_.max_zoom_index(pygame)
    for i, rect in ZOOM_BTNS:
        on = display_.ZOOM == i
        fits = i <= top
        pygame.draw.rect(screen, (210, 0, 0) if on else ((60, 60, 60) if fits else (35, 35, 35)), rect)
        label = f"{display_.ZOOMS[i]:g}x"
        txt = font_bold.render(label, True, "white" if fits else (110, 110, 110))
        screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.y + 4))


def draw_fader_buttons(screen, pygame, font, font_bold):
    from src import faders
    screen.blit(font.render(tr("Fader style"), True, "white"), (FADER_BTNS[0][1].x, FADER_BTNS[0][1].y - 12))
    old = faders.STYLE
    for i, rect in FADER_BTNS:
        on = old == i
        pygame.draw.rect(screen, (60, 0, 0) if on else (35, 35, 35), rect)
        pygame.draw.rect(screen, (210, 0, 0) if on else (70, 70, 70), rect, 1)
        faders.STYLE = i
        trk = faders.fader_track(screen, (150, 150, 150), (rect.centerx - 1, rect.y + 7, 3, rect.height - 14))
        faders.fader_cap(screen, "white", (rect.centerx - 7, rect.y + 16, 16, 7), trk)
    faders.STYLE = old


def draw_knob_buttons(screen, pygame, font, font_bold):
    from src import knobs
    screen.blit(font.render(tr("Knob style"), True, "white"), (KNOB_BTNS[0][1].x, KNOB_BTNS[0][1].y - 10))
    old = knobs.STYLE
    for i, rect in KNOB_BTNS:
        on = old == i
        pygame.draw.rect(screen, (60, 0, 0) if on else (35, 35, 35), rect)
        pygame.draw.rect(screen, (210, 0, 0) if on else (70, 70, 70), rect, 1)
        knobs.STYLE = i
        knobs.draw_knob(screen, rect.center, 12, 135 + 270 * 0.65, (0, 0, 0), "red")
    knobs.STYLE = old
    screen.blit(font.render(knobs.STYLES[old], True, (190, 190, 190)), (KNOB_BTNS[0][1].x, KNOB_BTNS[0][1].bottom + 4))


def draw_language_buttons(screen, pygame, font, font_bold):
    screen.blit(font.render(tr("Language") + " / Language", True, "white"), (LANG_BTNS[0][1].x, LANG_BTNS[0][1].y - 18))
    for lang, rect in LANG_BTNS:
        on = i18n.LANG == lang
        pygame.draw.rect(screen, (210, 0, 0) if on else (60, 60, 60), rect)
        label = "English" if lang == "en" else i18n.dos("Español")
        screen.blit(font_bold.render(label, True, "white"), (rect.x + 5, rect.y + 4))


def draw_skin_swatches(screen, pygame, Color, font):
    """Muestra cada skin con sus propios colores; la elegida con borde blanco y su nombre."""
    from config.variables import SKIN_BTNS
    first = SKIN_BTNS[0]
    screen.blit(font.render(tr("Skin color"), True, "white"), (first.x + 5, first.y - 22))
    for idx, rect in enumerate(SKIN_BTNS):
        sk = SKINS[idx]
        pygame.draw.rect(screen, sk["bg"], rect)                                   # fondo
        stripe = rect.h // 3
        pygame.draw.rect(screen, sk["steps"], (rect.x, rect.bottom - stripe, rect.w, stripe))   # steps
        pygame.draw.rect(screen, sk["led"], (rect.x + 3, rect.y + 3, 4, 4))                   # led
        selected = idx == Color.skin_selected
        pygame.draw.rect(screen, (255, 255, 255) if selected else (90, 90, 90), rect.inflate(4, 4) if selected else rect, 2 if selected else 1)
    name = SKINS[Color.skin_selected]["name"] if 0 <= Color.skin_selected < len(SKINS) else ""
    last = SKIN_BTNS[-1]
    screen.blit(font.render(name, True, "white"), (first.x + 5, last.bottom + 6))


def draw_settings(Pestania, screen, pygame, Botones, Color, font, font_bold, Sound, Seq):
       
        if not Pestania.settings or Pestania.confirm_close == True:
            return

        from config.variables import VISUAL_SCALE, COLOR_BTN1, COLOR_BTN2, COLOR_BTN3, COLOR_BTN4, COLOR_BTN5, COLOR_BTN6, FULL_SCR, MAX_LIM, SC_BUFF1, SC_BUFF2, SC_LATT1, SC_LATT2, SC1, SC2

        Botones.stop_now(Seq, pygame)       # Se detiene enseguida
        # Fondo de la pestaña (escalado)
        pygame.draw.rect(screen, (20, 20, 20), (180 * VISUAL_SCALE, 65 * VISUAL_SCALE, SETTINGS_W, 395))
        pygame.draw.rect(screen, (50, 50, 50), (180 * VISUAL_SCALE, 65 * VISUAL_SCALE - 20, SETTINGS_W, 35 * VISUAL_SCALE))        
        pygame.draw.rect(screen, (255, 0, 0), SC1)
        pygame.draw.rect(screen, (255, 0, 0), SC2)
        pygame.draw.rect(screen, (255, 0, 0), SC_LATT1)
        pygame.draw.rect(screen, (255, 0, 0), SC_LATT2)
        pygame.draw.rect(screen, (255, 0, 0), SC_BUFF1)
        pygame.draw.rect(screen, (255, 0, 0), SC_BUFF2)
        
        draw_skin_swatches(screen, pygame, Color, font)
        draw_language_buttons(screen, pygame, font, font_bold)
        draw_knob_buttons(screen, pygame, font, font_bold)
        draw_fader_buttons(screen, pygame, font, font_bold)
        draw_zoom_buttons(screen, pygame, font, font_bold)

        fsc_txt = font.render(tr("Full screen: "), True, (255, 255, 255))
        if Pestania.is_full_screen == True:
            pygame.draw.rect(screen, "red", FULL_SCR)
        else:
            pygame.draw.rect(screen, Color.g, FULL_SCR)
        
        screen.blit(fsc_txt, (FULL_SCR.x - 5, FULL_SCR.y - 22))

        pygame.draw.rect(screen, "red", MAX_LIM)
        max_txt = font.render(f"{tr('Max active sounds')}: {Sound.max_sounds}", True, (255, 255, 255))
        screen.blit(max_txt, (MAX_LIM.x - 5, MAX_LIM.y - 22))

        # Obtener los índices de los dispositivos predeterminados
        # (no sound card, or the device was unplugged: show it instead of crashing)
        try:
            _, output_device = sd.default.device
            output_info = sd.query_devices(output_device)
        except Exception:
            output_info = {"name": tr("No audio device")}

        # Título
        title = font_bold.render(tr("Audio Settings - Select Sound Card and Buffer"), True, (255, 255, 255))
        screen.blit(title, (140, 34))

        select_txt = font.render(tr("Select output audio card: "), True, (255, 255, 255))
        sum_txt = font_bold.render(">", True, (255, 255, 255))
        rest_txt = font_bold.render("<", True, (255, 255, 255))

        # Mostrar información del dispositivo de entrada y salida
        #device_input = font.render(f"Input: {input_info['name']}", True, (255, 255, 255))
        device_output = font.render(f"{tr('Output')}: {output_info['name']}: {sd.default.samplerate}", True, (255, 255, 255))
        device_latency = font.render(f"{tr('Latency')}: {Sound.latency * 1000:.2f} ms", True, (255, 255, 255))
        device_buffer = font.render(f"Buffer: {Sound.blocksize}", True, (255, 255, 255))

        screen.blit(select_txt, (190 * VISUAL_SCALE, 130 * VISUAL_SCALE - 40))
        screen.blit(rest_txt, (SC1.x + 2, SC1.y + 2))
        screen.blit(sum_txt, (SC2.x + 2, SC2.y + 2))        
        screen.blit(rest_txt, (SC_BUFF1.x + 2, SC_BUFF1.y + 2))
        screen.blit(sum_txt, (SC_BUFF2.x + 2, SC_BUFF2.y + 2))
        screen.blit(rest_txt, (SC_LATT1.x + 2, SC_LATT1.y + 2))
        screen.blit(sum_txt, (SC_LATT2.x + 2, SC_LATT2.y + 2))
        screen.blit(device_output, (190 * VISUAL_SCALE, 150 * VISUAL_SCALE - 40))
        screen.blit(device_latency, (190 * VISUAL_SCALE, SC_LATT1.y - 17))
        screen.blit(device_buffer, (190 * VISUAL_SCALE, SC_BUFF1.y - 20 * VISUAL_SCALE))


def handle_settings_click(pos, pygame, Pestania, Botones, Sound, Color, Seq):
    if not Pestania.settings or Pestania.confirm_close:
        return

    from config.variables import SC1, SC2, SC_LATT1, SC_BUFF1, SC_BUFF2, SC_LATT2, SKIN_BTNS
       
    screen = full_scr(pos, pygame, Pestania)
    limit_sounds(pos, pygame, Sound)
    # Manejo de clics en la pestaña de configuración
    if Seq.playing == False:
        
        if SC1.collidepoint(pos):
            print("Cambio audio -")
            Sound.change_audio_driver(0) # 0 para restar
        if SC2.collidepoint(pos):  
            print("Cambio audio +")
            Sound.change_audio_driver(1) # 1 para sumar

        if SC_LATT1.collidepoint(pos):
            Sound.change_audio_latency(0)
        if SC_LATT2.collidepoint(pos):
            Sound.change_audio_latency(1)
        

        if SC_BUFF1.collidepoint(pos):
            Sound.change_audio_buffer(0) # 0 para restar

        if SC_BUFF2.collidepoint(pos):        
            Sound.change_audio_buffer(1) # 1 para sumar
       
                        
        for idx, rect in enumerate(SKIN_BTNS):
            if rect.collidepoint(pos):
                apply_skin(Color, idx)
                Botones.skin_btn_check(idx)
                save_settings(Color)

        for lang, rect in LANG_BTNS:
            if rect.collidepoint(pos):
                i18n.set_lang(lang)
                save_settings(Color)

        for idx, rect in ZOOM_BTNS:
            if rect.collidepoint(pos):
                from src import display_
                display_.set_zoom(pygame, idx)
                save_settings(Color)

        for idx, rect in FADER_BTNS:
            if rect.collidepoint(pos):
                from src import faders
                faders.set_style(idx)
                save_settings(Color)

        for idx, rect in KNOB_BTNS:
            if rect.collidepoint(pos):
                from src import knobs
                knobs.set_style(idx)
                save_settings(Color)

         
   

def full_scr(pos, pygame, Pestania):
    from config.variables import FULL_SCR
    from src import display_
    if FULL_SCR.collidepoint(pos):
        Pestania.is_full_screen = not Pestania.is_full_screen
        return display_.set_fullscreen(pygame, Pestania.is_full_screen)


def limit_sounds(pos, pygame, Sound):
    from config.variables import MAX_LIM
    if MAX_LIM.collidepoint(pos) and pygame.mouse.get_pressed()[0]:
        if Sound.max_sounds <= Sound.MAX_S:
            Sound.max_sounds += 8
    
    if MAX_LIM.collidepoint and pygame.mouse.get_pressed()[2]:
        if Sound.max_sounds >= 18:
            Sound.max_sounds -= 8
    
    #print("Max active sounds ", Sound.max_sounds)