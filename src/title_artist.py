active_title = False
t_color = "white"

def draw_info(pygame, screen, font, Pestania):
    from config.variables import S_TITLE   
    texto = Pestania.title if len(Pestania.title) > 15 else Pestania.title[:15] + "..."
    title_ = font.render(texto, True, t_color)
    screen.blit(title_, (S_TITLE.x + 5, S_TITLE.y + 1))
    
  
def event_info(pos):
    from config.variables import S_TITLE
    global t_color, a_color, active_artist, active_title

    if S_TITLE.collidepoint(pos):
        active_artist = False
        active_title = not active_title
    else:
        active_title = False
   
    t_color = "red" if active_title else "white"
    

def event_info_key(pygame, Pestania, event):
    max_chars = 20
    if active_title:
        
        if event.key == pygame.K_BACKSPACE:
            Pestania.title = Pestania.title[:-1]
        elif len(Pestania.title) < max_chars:
            Pestania.title += event.unicode

   