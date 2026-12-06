import math
import random
from functools import partial

class LFO:
    active_lfos = []  # lista global

    def __init__(self, name="..", waveform="sine", rate=1.0, depth=1.0, target=None, rate_x=None, rate_y=None, depth_x=None, depth_y=None):
        self.name = name
        self.RADIUS = 16
        self.LFO_RATE_X = rate_x
        self.LFO_RATE_Y = rate_y
        self.LFO_DEPTH_X = depth_x
        self.LFO_DEPTH_Y = depth_y
        self.LFO_CENTER_D_X = self.LFO_DEPTH_X + 50
        self.LFO_CENTER_D_Y = rate_y
       
        self.LFO_CH_B_W = 15
        self.LFO_CH_B_H = 15
        self.LFO_CH_WAVE_X = self.LFO_CENTER_D_X + 100
        self.LFO_CH_WAVE_Y = rate_y - self.LFO_CH_B_H * 0.5

        self.waveform = waveform
        self.rate = rate            # velocidad de oscilación
        self.min_rate = 0.0         # opcional: límite mínimo del rate
        self.max_rate = 3.0        # opcional: límite máximo del rate

        self.depth = depth          # 0–1 cuánto usar del rango
        self.min_depth = 0.0
        self.max_depth = 1.0  # rango de salida del LFO

        self.center_depth = 0.5        # Valor inicial del centro
        self.min_center_depth = 0.0    # Valor mínimo permitido
        self.max_center_depth = 1.0    # Valor máximo permitido

        self.phase = 0.0
        self.last_random = 0.0
        self.target = target

        self.enabled_rate = False
        self.enabled_depth = False
        self.enabled_center_d = False
        self.last_y = -1

        self.targets = []  # en vez de un único target, guardamos varios
        self.targets_ranges = []
        self.enabled = True

        self.pattern_count = 32
        # Un diccionario donde cada pattern guarda sus targets y rangos
        self.pattern_targets = {
            i: [] for i in range(self.pattern_count)
        }

        

    def add_target(self, func, min_val=0.0, max_val=1.0, pattern_id=0):
        targets = self.pattern_targets[pattern_id]
        if not any(t[0] == func for t in targets):
            targets.append((func, min_val, max_val))


    def add_target_synth_res_cut(self, func, min_val=0.0, max_val=1.0, pattern_id=None):
        """Agrega un target específico a un pattern."""
        print(f"🔍 add_target recibió: func={func}, pattern_id={pattern_id}")
        
        # ✅ SI no se pasa pattern_id, intentar extraerlo
        # PERO si el partial solo tiene step_idx, pattern_id DEBE pasarse explícitamente
        if pattern_id is None and isinstance(func, partial) and len(func.args) > 1:
            pattern_id = func.args[0]  # Solo si tiene 2+ args
            print(f"   Extraído pattern_id={pattern_id} del partial")
        
        if pattern_id is None:
            print(f"   ⚠️ pattern_id es None, usando 0")
            pattern_id = 0
        
        if pattern_id not in self.pattern_targets:
            self.pattern_targets[pattern_id] = []
        
        targets = self.pattern_targets[pattern_id]
        if not any(t[0] is func or (isinstance(t[0], partial) and isinstance(func, partial) and 
                                    t[0].func == func.func and t[0].args == func.args) 
                for t in targets):
            print(f"   ✅ Agregando a pattern_targets[{pattern_id}]")
            targets.append((func, min_val, max_val))

    def remove_target_synth_res_cut(self, func, pattern_id=None):
        """Elimina un target de un pattern o de targets globales."""
        print(f"🔍 remove_target: func={func}, pattern_id={pattern_id}")
        
        if pattern_id is not None:
            if pattern_id not in self.pattern_targets:
                return
            
            print(f"🔍 Targets actuales en pattern {pattern_id}:")
            for idx, (f, mn, mx) in enumerate(self.pattern_targets[pattern_id]):
                print(f"  [{idx}] {f}")
            
            new_targets = []
            for (f, mn, mx) in self.pattern_targets[pattern_id]:
                should_remove = False
                
                # Si ambos son partial, comparar componentes
                if isinstance(func, partial) and isinstance(f, partial):
                    if (func.func == f.func and 
                        func.args == f.args and 
                        func.keywords == f.keywords):
                        should_remove = True
                        print(f"🔍 MATCH partial!")
                # Si ambos son bound methods, comparar __self__ y __func__
                elif (hasattr(func, '__self__') and hasattr(f, '__self__') and
                    hasattr(func, '__func__') and hasattr(f, '__func__')):
                    if func.__self__ is f.__self__ and func.__func__ is f.__func__:
                        should_remove = True
                        print(f"🔍 MATCH bound method!")
                # Último recurso: identidad
                elif f is func:
                    should_remove = True
                    print(f"🔍 MATCH identidad!")
                
                if not should_remove:
                    print(f"🔍 NO match, manteniendo")
                    new_targets.append((f, mn, mx))
            
            self.pattern_targets[pattern_id] = new_targets
            
            if not self.pattern_targets[pattern_id]:
                del self.pattern_targets[pattern_id]
        else:
            # ✅ Mismo fix para targets globales
            print(f"   Eliminando de targets globales ({len(self.targets)} targets)")
            new_targets = []
            for (f, mn, mx) in self.targets:
                should_remove = False
                
                if isinstance(func, partial) and isinstance(f, partial):
                    if (func.func == f.func and 
                        func.args == f.args and 
                        func.keywords == f.keywords):
                        should_remove = True
                elif (hasattr(func, '__self__') and hasattr(f, '__self__') and
                    hasattr(func, '__func__') and hasattr(f, '__func__')):
                    if func.__self__ is f.__self__ and func.__func__ is f.__func__:
                        should_remove = True
                elif f is func:
                    should_remove = True
                
                if should_remove:
                    print(f"   MATCH! Eliminando: {f}")
                else:
                    new_targets.append((f, mn, mx))
            
            self.targets = new_targets
            print(f"   targets globales después: {len(self.targets)}")
   
    
    def remove_target(self, func, pattern_id=0):       
        targets = self.pattern_targets[pattern_id]
        self.pattern_targets[pattern_id] = [
            (f, mn, mx) for (f, mn, mx) in targets if f != func
        ]

    def reset(self):
        """Reinicia la fase (pero conserva targets por pattern)."""
        self.phase = 0.0
        self.last_random = 0.0

    def tick(self, dt, pattern_id):
        if not self.enabled:
            return 0.0

        self.phase += dt * self.rate
        if self.phase > 1.0:
            self.phase -= 1.0

        # Generar forma de onda
        if self.waveform == "sine":
            raw = math.sin(2 * math.pi * self.phase)
        elif self.waveform == "square":
            raw = 1.0 if self.phase < 0.5 else -1.0
        elif self.waveform == "triangle":
            raw = 2 * abs(2 * self.phase - 1) - 1
        elif self.waveform == "random":
            if self.phase < dt * self.rate:
                self.last_random = random.uniform(-1, 1)
            raw = self.last_random
        else:
            raw = 0.0

        value = 0.0

        # Solo aplicamos targets del pattern activo
        for target, min_val, max_val in self.pattern_targets[pattern_id]:
            center = min_val + self.center_depth * (max_val - min_val)
            amplitude = (max_val - min_val) * self.depth / 2.0
            value = center + raw * amplitude
            value = max(min_val, min(max_val, value))
            target(value)

        return value

   


def lfo_check_mouse_up(lfos):
    #print("All lfo disabled , mouse is up")
    for lfo in lfos:
        lfo.enabled_rate = False
        lfo.enabled_depth = False
        lfo.enabled_center_d = False
    
    
def change_one_lfo_waveform(pygame, lfo_object):
    pos = pygame.mouse.get_pos()
    rect = pygame.Rect(lfo_object.LFO_CH_WAVE_X, lfo_object.LFO_CH_WAVE_Y, lfo_object.LFO_CH_B_W, lfo_object.LFO_CH_B_H)
    if rect.collidepoint(pos):            

        if lfo_object.waveform == "sine":
            lfo_object.waveform = "square"
        elif lfo_object.waveform == "square":
            lfo_object.waveform = "triangle"
        elif lfo_object.waveform == "triangle":
            lfo_object.waveform = "random"
        elif lfo_object.waveform == "random":
            lfo_object.waveform = "sine"
        else:
            print("Invalid waveform type, (change one lfo waveform)")
        
        return
           
    

        

def handle_one_lfo_click(pygame, lfo_object, type_id):       
        change_one_lfo_waveform(pygame, lfo_object)
        pos = pygame.mouse.get_pos()
        center, pos_x, pos_y, pot_val = check_lfo_type(lfo_object, type_id)    
        # calcular distancia del mouse al centro
        dx = pos[0] - center[0]
        dy = pos[1] - center[1]
        dist = (dx*dx + dy*dy) ** 0.5   # distancia euclidiana

        if dist <= lfo_object.RADIUS:   # dentro del círculo
            _, mouse_y = pygame.mouse.get_pos()
            if type_id == 0:
                lfo_object.enabled_rate = True     
            elif type_id == 1:
                lfo_object.enabled_depth = True
            elif type_id == 2:
                lfo_object.enabled_center_d = True      
            else:
                print("Error type id one lfo click")
                   
            lfo_object.last_y = mouse_y

            print("Lfo name: ", lfo_object.name, " type_id ", type_id)
            return
        

def handle_all_lfos_clicks(pygame, Pestania, lfos):
    if not Pestania.confirm_close and Pestania.lfo and not Pestania.lfo_envelope_btn:
        for lfo in lfos:             # recorre cada LFO
            for type_id in range(3): # recorre 0, 1, 2
                handle_one_lfo_click(pygame, lfo, type_id)
    

def handle_one_lfo_knob_drag(pygame, lfo_object, type_id):
    if type_id == 0:
        enabled = lfo_object.enabled_rate
    elif type_id == 1:
        enabled = lfo_object.enabled_depth
    elif type_id == 2:
        enabled = lfo_object.enabled_center_d
    else:
        enabled = False
        print("Error type id handle one lfo knob drag") 

    if enabled:
        MIN, MAX = check_lfo_min_max(lfo_object, type_id)
        mouse_y = pygame.mouse.get_pos()[1]
        dy = lfo_object.last_y - mouse_y  # Movimiento hacia arriba = positivo
        lfo_object.last_y = mouse_y
       
        if type_id == 0:
            sensitivity = 0.03 # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
        elif type_id == 1:
            sensitivity = 0.01 # Sensibilidad basada en el rango (MAYOR SENSIBILIDAD MAYOR SERA EL CAMBIO DE VALORES)
        elif type_id == 2:
            sensitivity = 0.01
        else:
            print("Error lfo type id...")   
       
        if type_id == 0:
            lfo_object.rate += dy * sensitivity
            lfo_object.rate = max(MIN, min(MAX, lfo_object.rate))
            #print("Lfo drag value", lfo_object.rate, " type_id ", type_id)
        elif type_id == 1:
            lfo_object.depth += dy * sensitivity
            lfo_object.depth = max(MIN, min(MAX, lfo_object.depth))
            #print("Lfo drag value", lfo_object.depth, " type_id ", type_id)
        elif type_id == 2:
            lfo_object.center_depth += dy * sensitivity
            lfo_object.center_depth = max(MIN, min(MAX, lfo_object.center_depth))
        else:
            print("Error one lfo drag type_id")  
       
        


def handle_all_lfos_drags(pygame, Pestania, lfos):
    if not Pestania.confirm_close and Pestania.lfo and not Pestania.lfo_envelope_btn:
        for lfo in lfos:             # recorre cada LFO
            for type_id in range(3): # recorre 0, 1, 2
                handle_one_lfo_knob_drag(pygame, lfo, type_id)
          
   
     
def check_lfo_type(lfo_object, type_id):
    if type_id == 0: # 0 para el rate 1 para el depth 
            pos_x = lfo_object.LFO_RATE_X
            pos_y = lfo_object.LFO_RATE_Y
            pot_val = lfo_object.rate        
    elif type_id == 1:
            pos_x = lfo_object.LFO_DEPTH_X
            pos_y = lfo_object.LFO_DEPTH_Y
            pot_val = lfo_object.depth        
    elif type_id == 2:
            pos_x = lfo_object.LFO_CENTER_D_X
            pos_y = lfo_object.LFO_CENTER_D_Y
            pot_val = lfo_object.center_depth       
    else:
        print("Error falta type_id existente del lfo type")
        return 

    center = pos_x, pos_y    
    return center, pos_x, pos_y, pot_val
     

def draw_rect_wave_color(pygame, screen, lfo_object, rect, font, type_id):
    MIN, MAX = check_lfo_min_max(lfo_object, type_id)

    val = lfo_object.tick(1/60.0, pattern_id=0)  # 0 o cualquier número fijo, porque no tiene targets por pattern

    value = (val - MIN) / (MAX - MIN)  # normalizar 0..1
    intensity = int(value * 255)

    # De negro a blanco según el valor del LFO
    color = (intensity, intensity, intensity)

    if lfo_object.waveform == "sine":
        text_color = (0, 255, 0) 
    elif lfo_object.waveform == "square":
        text_color = (255, 0, 0)
    elif lfo_object.waveform == "triangle":
        text_color = (0, 0, 255)
    elif lfo_object.waveform == "random":
        text_color = (255, 200, 0)
    else:
        print("Error lfo waveform in draw rect alpha")
        text_color = color

    pygame.draw.rect(screen, color, rect)
    text = font.render(f"{lfo_object.waveform}", True, text_color)
    screen.blit(text, (lfo_object.LFO_RATE_X + 155, lfo_object.LFO_RATE_Y - 5))

    


def check_lfo_min_max(lfo_object, type_id):
    if type_id == 0:
        MIN = lfo_object.min_rate
        MAX = lfo_object.max_rate
        return MIN, MAX
    elif type_id == 1:
        MIN = lfo_object.min_depth
        MAX = lfo_object.max_depth
        return MIN, MAX
    elif type_id == 2:
        MIN = lfo_object.min_center_depth
        MAX = lfo_object.max_center_depth
        return MIN, MAX
    else:    
        print("Error lfo type id draw one lfo knob")
        return None

def draw_change_waveform(pygame, screen, lfo_object, font):
    pygame.draw.rect(screen, (40, 40, 40), (lfo_object.LFO_CH_WAVE_X, lfo_object.LFO_CH_WAVE_Y, lfo_object.LFO_CH_B_W, lfo_object.LFO_CH_B_H))
    text = font.render(f">", True,"White") 
    screen.blit(text, (lfo_object.LFO_CH_WAVE_X + 5 , lfo_object.LFO_CH_WAVE_Y + 2))
        


def draw_one_lfo_knob(lfo_text: str, Color, lfo_object, pygame, screen, font, type_id):
        if type_id == 0:
            intensidad = 88     # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
        elif type_id == 1:
            intensidad = 264    # Intensidad de giro (SI EL RANGO DE VALORES ES MUY ALTO EL NUMERO DEBE SER MENOR)
        elif type_id == 2:
            intensidad = 264     
        else:
            print("Error lfo type one lfo knob intensidad")
                   
        text = font.render(f"{lfo_text}", True, Color.w)
        MIN, MAX = check_lfo_min_max(lfo_object, type_id)
        center, pos_x, pos_y, pot_val = check_lfo_type(lfo_object, type_id)     
        screen.blit(text, (pos_x - 15, pos_y - 30))
              
        value = max(MIN, min(MAX, pot_val if pot_val is not None else MIN))
        angle = value * intensidad
        angle -= 230   # centrar el ángulo de -135° a +135° (DEPENDE DEL RANGO DE VALORES)

        color = Color.bk_knob if Color.skin_selected != 0 else Color.semi_bk_knob
        pygame.draw.circle(screen, color, center, lfo_object.RADIUS) # Dibuja el pote (círculo negro)
        # Calcular la posición del punto rojo
        inner_radius = lfo_object.RADIUS - 6
        rad = math.radians(angle)
        x = center[0] + inner_radius * math.cos(rad)
        y = center[1] + inner_radius * math.sin(rad)
                
        pygame.draw.circle(screen, "red", (int(x), int(y)), 2)
        
        draw_rect_wave_color(pygame, screen, lfo_object, (lfo_object.LFO_RATE_X + 150, lfo_object.LFO_RATE_Y - 10, 60, 20), font, type_id)
        draw_change_waveform(pygame, screen, lfo_object, font)


def draw_lfos_knobs(Pestania, Color, pygame, screen, font, lfos):
        if not Pestania.confirm_close and Pestania.lfo and not Pestania.lfo_envelope_btn: 
            lfo_num = 1       
            for lfo in lfos:
                draw_one_lfo_knob(f"Lfo {lfo_num} Rate", Color, lfo, pygame, screen, font, 0)
                draw_one_lfo_knob("Depth", Color, lfo, pygame, screen, font, 1)
                draw_one_lfo_knob("Center", Color, lfo, pygame, screen, font, 2)
                lfo_num += 1


def draw_lfo_buton(pygame, font, screen, pos_x, pos_y, enabled:bool, lfo_num, draw_en:bool, w=15, h=15, dif_x= -5, dif_y= 70):
    from config.variables import Color
    colors = Color.lfo_colors
    
    if enabled and 0 <= lfo_num < len(colors):
        color = colors[lfo_num]
    else:
        color = "black"

    if draw_en or enabled:
        pygame.draw.rect(screen, color, (pos_x + dif_x, pos_y + dif_y, w, h))        
        textcolor = (40, 0, 0) if enabled else (180, 180, 180)
        text = font.render(f"{lfo_num + 1}", True, textcolor)
        screen.blit(text, (pos_x, pos_y + dif_y))

def handle_lfo_click(lfos, pygame, Seq, pos_x, pos_y, number, set_value_func, lfo_enabled: bool, w=15, h=15, dif_x=-5, dif_y=70):
    pos = pygame.mouse.get_pos() 
    rect = pygame.Rect(pos_x + dif_x, pos_y + dif_y, w, h)

    # Pattern actual si Seq no es None, si es None usamos 0 (global)
    pattern_id = Seq.patt - 1 if Seq is not None else 0
        
    # ✅ Click derecho → cambiar número del LFO
    if rect.collidepoint(pos) and pygame.mouse.get_pressed()[2] and not lfo_enabled:
        number = (number + 1) % 8
        print(f"➡️ Cambiado a LFO {number}")
        return number, lfo_enabled  

    # Seleccionamos el objeto LFO real usando el índice
    lfo_obj = lfos[number]

    # ✅ Click izquierdo → activar/desactivar LFO
    if rect.collidepoint(pos) and pygame.mouse.get_pressed()[0]:    
        if not lfo_enabled:
            print("🔵 Activando LFO")
            lfo_obj.add_target(set_value_func, pattern_id=pattern_id)
            if lfo_obj not in LFO.active_lfos:
                LFO.active_lfos.append(lfo_obj)
            lfo_enabled = True
        else:
            print("🔴 Desactivando LFO")
            lfo_obj.remove_target(set_value_func, pattern_id=pattern_id)
            if not lfo_obj.pattern_targets[pattern_id] and lfo_obj in LFO.active_lfos:
                LFO.active_lfos.remove(lfo_obj)
            lfo_enabled = False

    # Devuelve el estado actualizado
    return number, lfo_enabled