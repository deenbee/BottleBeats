import threading
from tkinter import W


class LFOEnvelope:
    _contador = -1

    def __init__(self, pygame, screen, x, y, width, height):
        from config.variables import font, font_bold, VISUAL_SCALE
        
        LFOEnvelope._contador += 1
        self.id = LFOEnvelope._contador
        self.pygame = pygame
        self.screen = screen
        self.font = font
        self.font_bold = font_bold
        self.X = x
        self.Y = y
        self.W = width
        self.H = height
        self.BASE_SPEED = 0.0005

        # Crear el rectángulo base
        self.rect = pygame.Rect(x, y, width, height)

        # Puntos base iniciales (dentro del rect)
        self.points = [
            [self.rect.left, self.rect.bottom - 20],
            [self.rect.left + self.rect.width * 0.33, self.rect.top + 30],
            [self.rect.left + self.rect.width * 0.66, self.rect.bottom - 50],
            [self.rect.right, self.rect.bottom - 20],
        ]

        self.dragging = None
        self.active = False        # si está activado el recorrido
        self.loop = False         # si debe reiniciar al llegar al final
        self.pos = 0.0            # posición del recorrido (0.0 a 1.0)
        self.duration = 1.0       # duración del recorrido en segundos
        self.progress = 0.0
        self.speed = self.BASE_SPEED
        self.lock = threading.Lock()

        
        # Lista de targets: (objeto, atributo, min_val, max_val)
        self.targets = []

        self.RESET_DIVISIONS = {
            1:  "1/16",
            2:  "1/8",
            3:  "3/16",
            4:  "1/4",
            5:  "5/16",
            6:  "3/8",
            7:  "7/16",
            8:  "1/2",
            9:  "9/16",
            10: "5/8",
            11: "11/16",
            12: "3/4",
            13: "13/16",
            14: "7/8",
            15: "15/16",
            16: "1/1"
        }
        self.step_index = 0
        self.step_reset = 16
        self.ON_OFF = pygame.Rect(int(self.X + 125 * VISUAL_SCALE), int(self.Y - 13 * VISUAL_SCALE), 10, 10)
        self.RST_RES = pygame.Rect(int(self.X + self.W + 10 * VISUAL_SCALE), int(self.Y + 5 * VISUAL_SCALE), 20, 20)
        self.RST_SUM = pygame.Rect(int(self.X + self.W + 40 * VISUAL_SCALE), int(self.Y + 5 * VISUAL_SCALE), 20, 20)
        self.LOOP_B = pygame.Rect(int(self.X + self.W + 49 * VISUAL_SCALE), int(self.Y + 40 * VISUAL_SCALE), 10, 10)


    def draw_envelope_text_buttons(self):
        text = self.font_bold.render(f"LFO Envelope {self.id + 1}", True, "white")  
        self.screen.blit(text, (self.X + 5, self.Y - 13))

        self.pygame.draw.rect(self.screen, "red" if self.active else (32, 0, 0), (self.ON_OFF))
        text = self.font.render(f"On/off", True, "white")  
        self.screen.blit(text, (self.ON_OFF.x + 15, self.ON_OFF.y - 2))

        self.pygame.draw.rect(self.screen, "black", (self.RST_RES))
        text = self.font_bold.render(f"-", True, "white")  
        self.screen.blit(text, (self.RST_RES.x + 5, self.RST_RES.y + 5))
        self.pygame.draw.rect(self.screen, "black", (self.RST_SUM))
        text = self.font_bold.render(f"+", True, "white")  
        self.screen.blit(text, (self.RST_SUM.x + 5, self.RST_SUM.y + 5))
        text = self.font_bold.render(f"{self.RESET_DIVISIONS[self.step_reset]}", True, "white")  
        self.screen.blit(text, (self.RST_SUM.x + 30, self.RST_RES.y + 5))

        text = self.font_bold.render("Loop", True, "white")  
        self.screen.blit(text, (self.LOOP_B.x - 30, self.LOOP_B.y - 2))
        self.pygame.draw.rect(self.screen, "red" if self.loop else (32, 0, 0), (self.LOOP_B))


    def handle_envelope_buttons(self, pos):        
        if self.RST_RES.collidepoint(pos) and self.step_reset > 1:
            self.step_reset -= 1
            # recalcular la velocidad según la cantidad de steps
            self.speed = self.BASE_SPEED * (16 / self.step_reset)
            return

        if self.RST_SUM.collidepoint(pos) and self.step_reset < 16:
            self.step_reset += 1
            # recalcular la velocidad según la cantidad de steps
            self.speed = self.BASE_SPEED * (16 / self.step_reset)
            return
        
        if self.ON_OFF.collidepoint(pos):
            self.active = not self.active
            return
        
        if self.LOOP_B.collidepoint(pos):
            self.loop = not self.loop
            return


    def remove_target(self, target_obj, channel_idx):
        """Elimina un target específico según objeto y canal."""
        self.targets = [
            t for t in self.targets
            if not (t[0] == target_obj and t[1] == channel_idx)
        ]


    def add_target(self, target_obj, channel_idx, min_val=0.0, max_val=1.0):
        """Agrega un target con su rango de valores."""
        self.targets.append((target_obj, channel_idx, min_val, max_val))
    

    def get_value(self):
        """Interpolación de la curva según progress, mapeando a min_val–max_val de cada target."""
        x_pos = self.rect.left + self.progress * self.rect.width

        for i in range(len(self.points) - 1):
            x1, y1 = self.points[i]
            x2, y2 = self.points[i + 1]
            if x1 <= x_pos <= x2:
                t = (x_pos - x1) / (x2 - x1)
                y = y1 + t * (y2 - y1)

                # Normalizar Y usando altura total del rect, no solo puntos
                min_y = self.rect.top
                max_y = self.rect.bottom
                norm = 1 - (y - min_y) / (max_y - min_y)  # arriba = 1, abajo = 0

                # Aplicar para todos los targets
                for target_obj, channel_idx, min_val, max_val in self.targets:
                    value = min_val + norm * (max_val - min_val)
                    target_obj[channel_idx] = value

                return norm

        return 0.0


    def update(self):
        """Avanza el progreso y aplica valores a los targets."""
        if not self.active:
            return

        self.progress += self.speed
        if self.progress >= 1.0:
            if self.loop:
                self.progress = 0.0
            else:
                self.active = False

        # aplicar valor de la curva a cada target
        self.get_value()

 
    
    def reset(self):
        """Resetea el LFO y lo activa nuevamente."""
        with self.lock:
            self.progress = 0.0
            self.step_index = 0
            #self.active = True

    def deactivate(self):
        with self.lock:
            self.active = False

    def get_pos_from_progress(self, progress):
        """
        Devuelve (x, y) interpolado según progress (0.0 - 1.0)
        recorriendo la curva definida por self.points.
        """
        # Calcular la longitud total de todos los segmentos
        segment_lengths = []
        total_length = 0
        for i in range(len(self.points) - 1):
            x1, y1 = self.points[i]
            x2, y2 = self.points[i + 1]
            length = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
            segment_lengths.append(length)
            total_length += length

        # Determinar en qué segmento cae el progreso
        distance_along = progress * total_length
        acc = 0
        for i, seg_len in enumerate(segment_lengths):
            if acc + seg_len >= distance_along:
                t = (distance_along - acc) / seg_len
                x1, y1 = self.points[i]
                x2, y2 = self.points[i + 1]
                x_pos = x1 + t * (x2 - x1)
                y_pos = y1 + t * (y2 - y1)
               
                return x_pos, y_pos
            acc += seg_len

        return self.points[-1]


    def draw_slider_mouse_text_value(self):
        if self.dragging is None:
            return

        # Valor relativo dentro del rect (0 abajo, 1 arriba)
        y_pixel = self.points[self.dragging][1]
        value = (self.rect.bottom - y_pixel) / self.rect.height * 100  # 0-100 invertido

        pos = self.pygame.mouse.get_pos()
        rect = self.pygame.Rect(pos[0] + 2, pos[1] - 16, 35, 14)
        self.pygame.draw.rect(self.screen, "black", rect)
        text = self.font_bold.render(f"{value:.2f}", True, "white")
        text_rect = text.get_rect(center=(pos[0] + 20, pos[1] - 10))
        self.screen.blit(text, text_rect)

 
  
    # --- Dibuja la curva y el punto del recorrido ---
    def draw_with_progress(self, Pestania):
        if not Pestania.confirm_close and Pestania.lfo_envelope_btn and Pestania.lfo:
            # Dibujar fondo de la gráfica
            self.pygame.draw.rect(self.screen, (30, 30, 30), self.rect)  # gris oscuro

            # Dibujar líneas base
            for i in range(len(self.points) - 1):
                self.pygame.draw.line(self.screen, "white", self.points[i], self.points[i + 1], 2)

            # Dibujar puntos editables
            for p in self.points:
                self.pygame.draw.circle(self.screen, "green", (int(p[0]), int(p[1])), 5)

            # Dibujar punto animado (si está activo)
            with self.lock:
                if self.active:
                    x, y = self.get_pos_from_progress(self.progress)
                    #print("Estado de x y func from_progress valor de y ", y, " id del objeto lfo", self.id)
                    self.pygame.draw.circle(self.screen, "cyan", (int(x), int(y)), 6)
            
            self.draw_slider_mouse_text_value()
            self.draw_envelope_text_buttons()
       

    def handle_event(self, event, Pestania):
        if not Pestania.confirm_close and Pestania.lfo_envelope_btn and Pestania.lfo:
            if event.type == self.pygame.MOUSEBUTTONDOWN:
                self.handle_envelope_buttons(event.pos)

                for i, p in enumerate(self.points):
                    if self.pygame.Rect(p[0] - 6, p[1] - 6, 12, 12).collidepoint(event.pos):
                        self.dragging = i

            elif event.type == self.pygame.MOUSEBUTTONUP:
                self.dragging = None

            elif event.type == self.pygame.MOUSEMOTION and self.dragging is not None:
                i = self.dragging
                x, y = event.pos

                # Limitar dentro del área general del LFO
                x = max(self.rect.left, min(x, self.rect.right))
                y = max(self.rect.top, min(y, self.rect.bottom))

                # 🔒 Si es el primer o último punto, solo mover en Y
                if i == 0 or i == len(self.points) - 1:
                    self.points[i][1] = y
                    return

                # 🧭 Limitar X según los puntos vecinos
                x = max(self.points[i - 1][0] + 5, min(x, self.points[i + 1][0] - 5))

                self.points[i] = [x, y]
                
                #print(f"[EDIT] env {self.id} -> puntos actualizados: {self.points}")