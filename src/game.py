import pygame
import random

PX = 125
PY = 20
W = 360
H = 5


#botellas = []

P_BK = pygame.Rect(PX, PY, W, W+70)
P_SUP = pygame.Rect(PX, PY, W, H)
P_LEFT = pygame.Rect(PX, PY, H, W+70)
P_RIGHT = pygame.Rect(PX+360, PY, H, W+70)
P_INF = pygame.Rect(PX, PY+430, W+H, H)

class Point_:
    def __init__(self, screen):
        self.time = 0
        self.visible = False
        self.x = random.randint(PX+H+10, PX+350)
        self.y = random.randint(PY+H, PY+30)

        self.speed_x = random.uniform(-2.0, 2.0)
        self.speed_y = random.uniform(0.5, 1.2)
        self.t_limit = random.randint(50, 200)
        self.screen = screen

        self.radius = random.randint(2, 6)
        R = random.randint(80, 255)
        G = random.randint(80, 255)
        B = random.randint(80, 255)
        self.color = (R, G, B)


    def draw_point(self):
        if self.visible:
            self.time += 1
            self.x += self.speed_x
            self.y += self.speed_y
            center = self.x, self.y
            self.OBJ =  pygame.draw.circle(self.screen, self.color, center, self.radius)
            if self.time >= self.t_limit:
                self.visible = False

        if self.x - self.radius < P_LEFT.x+H or self.x + self.radius > P_RIGHT.x:
            self.visible = False

        if self.y + self.radius > P_INF.y+H or self.y - self.radius < P_SUP.y:
            self.visible = False


class Bala:

    balas = []

    def __init__(self, x, y, speed=3):
        self.x = x
        self.y = y
        self.radius = 2
        self.speed = speed
        self.dead = False
        self.rect = pygame.Rect(self.x, self.y, 6, 6)
        self.time = 0

    def update(self):
        self.y -= self.speed  # sube la bala
        self.rect = pygame.Rect(self.x - 3, self.y - 3, 6, 6)
        if self.y < PY+H:        # si sale de pantalla
            self.dead = True  # marcar como muerta
  
    def draw(self, screen):
        pygame.draw.circle(screen, (255, 255, 0), (self.x, self.y), self.radius)
        #pygame.draw.rect(screen, "white",  self.rect)
        self.time += 1
        if self.time < 8:
            pygame.draw.circle(screen, (190, 55, 0), (self.x, self.y), 5)
            pygame.draw.circle(screen, (221, 215, 0), (self.x, self.y), 4)
            pygame.draw.circle(screen, (255, 255, 0), (self.x, self.y), 2)
       




class Player_:

    def __init__(self, screen, Color, font):
        
        self.nueva_bala = 0
        self.font = font
        self.screen = screen
        self.Color = Color
        self.score = 0
        self.H = 8
        self.W = 50
        self.speed = 4

        self.x = int(PX+W / 2) - (self.W / 2) 
        self.y = int(PY+W+30)
        self.limit = False
        self.clicked = False
        self.last_y = 0
        self.last_x = 0

        self.position()


    def position(self):     
        self.INF = pygame.Rect(self.x, self.y+self.H, self.W, self.H)
        self.MID = pygame.Rect(self.INF.x + (self.W*0.17), self.y+4, self.W * 0.7, self.H*0.5)
        self.SUP = pygame.Rect(self.MID.x + (self.W*0.22) , self.y-self.H+8, self.W * 0.22, self.H*0.5) 

    def draw_score(self):
        text = self.font.render(f"Bottle Beats: {self.score}", True, (0, 255, 0))
        self.screen.blit(text, (P_LEFT.x+10, P_SUP.y+8))


    def draw_player(self):
        self.position()
        pygame.draw.rect(self.screen, self.Color.game, self.SUP)
        pygame.draw.rect(self.screen, self.Color.game, self.MID)
        pygame.draw.rect(self.screen, self.Color.game, self.INF)
        self.draw_score()


    
    def limit_move(self):
        
        if self.INF.x <= PX+H:
            self.limit=True
            self.x=PX+1+H
            self.x+=1       
        elif self.INF.x+self.W >= PX+W:
            self.limit=True
            self.x=PX+W-1-self.W
            self.x-=1

                   
        if self.INF.y+self.H > P_INF.y:
            self.limit=True
            self.y = P_INF.y-self.H*2
            #self.y -=1
        elif self.INF.y < 40:
            self.limit = True
            self.y = self.INF.y+1
            #self.y += 1


        if self.INF.x >= PX and self.INF.x+self.W <= PX+W:
            self.limit=False

        if self.INF.y+self.H < P_INF.y and self.INF.y > 40:
            self.limit = False

    

    def handle_events(self, event, Pestania):
        if Pestania.confirm_close or not Pestania.game:
            return

              
        keys = pygame.key.get_pressed()
        #print("Tecla presionada A" , keys[pygame.K_a])
        #print("Tecla presionada D" , keys[pygame.K_d])
        if not self.limit:
            if keys[pygame.K_a]:
                self.x -= 5
                print("A")
            if keys[pygame.K_d]:
                self.x += 5
                print("D")
                
         
            self.limit_move()

        if event.type == pygame.MOUSEBUTTONUP:
            self.clicked = False
           

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            if self.INF.collidepoint(pos) or self.MID.collidepoint(pos) or self.SUP.collidepoint(pos):
                self.clicked = True
                self.last_x, self.last_y = pos
                #print("Se clikeo el player")
                

        if event.type == pygame.MOUSEMOTION and self.clicked:
            mx, my = pygame.mouse.get_pos()            
            self.limit_move()               
            if not self.limit:
                dx = mx - self.last_x
                #dy = my - self.last_y
                # Mover el objeto
                self.x += dx
                #self.y += dy  # (solo si querés también mover en Y)

                # Actualizar referencia
                self.last_x, self.last_y = mx, my
                #print("Se mueve el player")
        

      

        
class Botella:

    count = 0
  
    def __init__(self, screen, base_image):
        self.surface = screen         
        self.scale = random.uniform(0.8, 1.1)
        self.width = int(19 * self.scale)
        self.height = int(70 * self.scale)

        self.x = random.uniform(P_LEFT.x+self.width, P_RIGHT.x - self.width-10)
        self.y = random.randint(50, 180)
        self.pos = self.x, self.y
        self.color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        scaled_image = pygame.transform.scale(base_image, (self.width, self.height))
        self.image = self.tintar(scaled_image, self.color)
        
        self.sentido = random.randint(-1, 1)
        self.visible = False
        self.time = 0
        self.t_lim = 60
        self.angulo = 0
        self.speed = random.randint(1,4)

        self.update_pos()

    def tintar(self, imagen, color):
        img_tintada = imagen.copy()
        img_tintada.fill(color + (0,), special_flags=pygame.BLEND_RGBA_ADD)    
        return img_tintada

    def update_pos(self):
        # rotar la imagen
        rotated_img = pygame.transform.rotate(self.image, -self.angulo)
        # actualizar rect para colisiones centrado en la posición real
        self.rect = rotated_img.get_rect(center=(self.x + self.width//2, self.y + self.height//2))        
        #test =  pygame.Rect(0, 0, self.width, self.width)
        #test.center = self.rect.center  # mantenerlo centrado respecto a la botella
        #pygame.draw.rect(self.surface, "red",  test) # Probar posicion     
        return rotated_img
           

    def draw(self, screen):
        if self.visible:
            self.time += 1
            if self.sentido <= 0:
                self.angulo -= self.speed
            else:
                self.angulo += self.speed

            if self.angulo > 360 or self.angulo < -360:
                self.angulo = 0

            rotated_img = self.update_pos()                
            screen.blit(rotated_img, self.rect.topleft)

            if self.time > self.t_lim:
                self.visible = False
                self.time = 0


def create_point(Seq, Botellas):
   
    for ch in range (30):
        if Seq.act_channs[ch] and Seq.playing:
            Botellas[Botella.count].visible = True
            Botellas[Botella.count].time = 0
            Botellas[Botella.count].x = random.randint(P_LEFT.x+Botellas[Botella.count].width+10, P_RIGHT.x-Botellas[Botella.count].width-10)
            
            Botella.count += 1
            
            if Botella.count >= 100:
                Botella.count = 0

            Seq.act_channs[ch] = False
           

def draw_point(Botellas, screen):
    for pt in range (100):
        Botellas[pt].draw(screen)

def create_bala(player, Seq, step):  
    if player.clicked and Seq.s_idx % 16 == step and Seq.playing and player.nueva_bala==0:
        Bala.balas.append(Bala(player.SUP.x, player.SUP.y))  # crear nueva bala
        player.nueva_bala +=1
    
    if Seq.s_idx % 16 == step + 1:
        player.nueva_bala=0


def detect_collision(bala, Botellas, Player, screen):
    for bot in Botellas:
        if not bala.dead and bot.rect.colliderect(bala.rect) and bot.visible:
            #print("Coliciona la bala con la botella ", bt.x, " ", bt.y)
            Player.score += 10
            bala.dead = True
            bot.visible = False
            bot.time = 0
            bot.x = random.uniform(P_LEFT.x+bot.width, P_RIGHT.x - bot.width-10)
            bot.y = random.randint(50, 180)
            pygame.draw.circle(screen, (255, 255, 0), (bala.x, bala.y), 5)



def draw_game(Pestania, screen, Color, Player, Seq, Botellas):
    if Pestania.confirm_close or not Pestania.game:
        return
    
    pygame.draw.rect(screen, (20, 20, 20), P_BK)

    create_point(Seq, Botellas)
    draw_point(Botellas, screen) 
    Player.draw_player()
    create_bala(Player, Seq, 0)
    create_bala(Player, Seq, 4)
    create_bala(Player, Seq, 8)
    create_bala(Player, Seq, 12)
                        
    # 🔹 Actualizar
    for b in Bala.balas:
        b.update()
       
    # 🔹 Eliminar balas muertas
    Bala.balas = [b for b in Bala.balas if not b.dead]
    
    for b in Bala.balas:
        b.draw(screen)
        detect_collision(b, Botellas, Player, screen)
    
    pygame.draw.rect(screen, Color.game, P_SUP)
    pygame.draw.rect(screen, Color.game, P_LEFT)
    pygame.draw.rect(screen, Color.game, P_RIGHT)
    pygame.draw.rect(screen, Color.game, P_INF)