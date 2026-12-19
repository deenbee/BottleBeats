from src.i18n import tr
from config.variables import SP_WIDTH, SP_MARGIN, SP_HEIGHT, S_LONG, SP_X, SP_Y

def draw_song_x_y(i):
    fila = i // 12
    columna = i % 12
    x = SP_X + columna * (SP_WIDTH + SP_MARGIN)
    y = SP_Y + fila * (SP_HEIGHT + 20)
    return x, y

def draw_song(Pestania, Seq, font, font_bold, screen, pygame):
    if not Pestania.song or Pestania.confirm_close:
        return

    text = font_bold.render(tr("Song position") + ":", True, "white")
    screen.blit(text, (SP_X, SP_Y - SP_HEIGHT - 15))
    text = font_bold.render(f"{Seq.apt}", True, "red")
    screen.blit(text, (SP_X + 120, SP_Y - SP_HEIGHT - 15))

    text = font_bold.render(tr("Pattern") + ":", True, "white")
    screen.blit(text, (SP_X * 6, SP_Y - SP_HEIGHT - 15))
    text = font_bold.render(f"{Seq.patt_state[Seq.apt - 1]}", True, "green")
    screen.blit(text, (SP_X * 6 + 60, SP_Y - SP_HEIGHT - 15))

    for i in range(S_LONG):
        x, y = draw_song_x_y(i)

        if i < Seq.tpt:              
            color = "red" if Seq.apt - 1 == i else "white"
            text = font_bold.render(f"{i+1:03}", True, "white")
            screen.blit(text, (x - 1, y - (SP_HEIGHT / 2)-4))
                  
            pygame.draw.rect(screen, color, (x, y, SP_WIDTH+3, SP_HEIGHT+3), width=1)

            color = "green" if Seq.apt - 1 == i else "white"
            text = font.render(f"{Seq.patt_state[i]:02}", True, color)
            screen.blit(text, (x + 2, y + 2))
                
        elif i >= 0 and i < S_LONG:
               
            text = font_bold.render(f"{i+1:03}", True, "gray")
            text.set_alpha(30)
            screen.blit(text, (x - 1, y - (SP_HEIGHT / 2)))
               
            rect_surface = pygame.Surface((SP_WIDTH, SP_HEIGHT), pygame.SRCALPHA) # Crear Surface con canal alfa
            color = (128, 128, 128, 40)             
            pygame.draw.rect(rect_surface, color, (0, 0, SP_WIDTH+3, SP_HEIGHT+3), width=1)
            screen.blit(rect_surface, (x, y))
            #print("Draw_ui error fuera de rango de i con el valor de ", i , " de largo S_LONG ", S_LONG)
            text = font.render(f"{Seq.patt_state[i]:02}", True, "gray")
            text.set_alpha(30)
            screen.blit(text, (x + 2, y + 2))
            #print("i range ", i, " de slong ", S_LONG)



def handle_song_patterns(pos, Pestania, pygame, Seq):     
    if not Pestania.song or Pestania.confirm_close:
        return
    
    for i in range(S_LONG):
        sx, sy = draw_song_x_y(i)
        s_rect = pygame.Rect(sx, sy, SP_WIDTH, SP_HEIGHT)
           
        if s_rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] and Seq.patt_state[i] < 32:
                Seq.patt_state[i] += 1
            elif pygame.mouse.get_pressed()[2] and Seq.patt_state[i] > 1:
                Seq.patt_state[i] -= 1