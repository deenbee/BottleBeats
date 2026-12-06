class Ver_info:

    def __init__(self, screen, pygame, font, font_bold):
        self.screen = screen
        self.ver_ = "0.6.5 Beta"
        self.last_update = "15 Nov 2025"
        self.author = "© Danubio Rodriguez"
        self.color = (255, 255, 255)
        self.font_bold = font_bold
        self.font = font
        self.pygame = pygame
        
        self.pic = self.pygame.image.load("assets/images/bottlebeats.png")
        self.pic_exit = self.pygame.image.load("assets/images/bottle.png")
      
    def mostrar_version_(self, x, y):
        self.ver_txt = self.font_bold.render(f"Version: {self.ver_}", True, self.color)
        self.screen.blit(self.ver_txt, (x, y))

        self.last_txt = self.font_bold.render(f"Last update {self.last_update}", True, self.color)
        self.screen.blit(self.last_txt, (x , y + 20))

        self.by_txt = self.font_bold.render(f"Developer: {self.author}", True, self.color)
        self.screen.blit(self.by_txt, (x , y + 40))

        self.text1 = self.font_bold.render("Special thanks to: ", True, self.color)
        self.text2 = self.font.render("Danubio R: https://github.com/deenbee", True, self.color)
        self.text3 = self.font.render("Pygame: https://www.pygame.org", True, self.color)
        self.text4 = self.font.render("Sound-Device: https://github.com/spatialaudio/python-sounddevice/", True, self.color)
        #self.text5 = self.font.render("Grok3 and Chat-Gpt", True, self.color)

        self.screen.blit(self.text1, (x , y + 220))
        self.screen.blit(self.text2, (x , y + 250))
        self.screen.blit(self.text3, (x , y + 270))
        self.screen.blit(self.text4, (x , y + 290))
        #self.screen.blit(self.text5, (x , y + 310))

        pic = self.pygame.image.load("assets/images/bottlebeats.png")
        pic_rec = pic.get_rect(center=(x + 360, y + 150))
        self.screen.blit(pic, pic_rec)

    
    def logo_escalado(self, pos_x, pos_y, size_x, size_y):
        
        self.pic_scale = self.pygame.transform.scale(self.pic, (size_x, size_y))  # Se pasa como tupla
        self.pic_rec = self.pic_scale.get_rect(center=(pos_x, pos_y))  # Se usa pic_scale en lugar de pic
        self.screen.blit(self.pic_scale, self.pic_rec)

    def exit_image(self, pos_x, pos_y, size_x, size_y):
        
        self.pic_exit_scale = self.pygame.transform.scale(self.pic_exit, (size_x, size_y))  # Se pasa como tupla
        self.pic_exit_rec = self.pic_exit_scale.get_rect(center=(pos_x, pos_y))  # Se usa pic_scale en lugar de pic
        self.screen.blit(self.pic_exit_scale, self.pic_exit_rec)


      
       
def draw_about(Pestania, pygame, screen, ver, font_bold):
    if not Pestania.about or Pestania.confirm_close:
        return
    # Fondo de la pestaña 
    from config.variables import ABOUT_REC1, ABOUT_REC2

    pygame.draw.rect(screen, (50, 50, 50), ABOUT_REC1)
    pygame.draw.rect(screen, (20, 20, 20), ABOUT_REC2)

    # Título
    title_about = font_bold.render("About Bottle Beats", True, (255, 255, 255))
    screen.blit(title_about, (60, 60))
    ver.mostrar_version_(60, 100)