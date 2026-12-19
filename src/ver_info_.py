from src.i18n import tr_u

DONATE_URL = "https://www.paypal.com/paypalme/dnbstartrek"


class Ver_info:

    def __init__(self, screen, pygame, font, font_bold):
        self.screen = screen
        self.ver_ = "2.0"
        self.last_update = "19 Dec 2026"
        self.author = "© Danubio Rodriguez"
        self.color = (255, 255, 255)
        self.font_bold = font_bold
        self.font = font
        self.pygame = pygame
        
        self.pic = self.pygame.image.load("assets/images/bottlebeats.png")
        self.pic_exit = self.pygame.image.load("assets/images/bottle.png")
      
    def mostrar_version_(self, x, y):
        self.ver_txt = self.font_bold.render(f"{tr_u('Version')}: {self.ver_}", True, self.color)
        self.screen.blit(self.ver_txt, (x, y))

        self.last_txt = self.font_bold.render(f"{tr_u('Last update')} {self.last_update}", True, self.color)
        self.screen.blit(self.last_txt, (x , y + 20))

        self.by_txt = self.font_bold.render(f"{tr_u('Developer')}: {self.author}", True, self.color)
        self.screen.blit(self.by_txt, (x , y + 40))

        self.text1 = self.font_bold.render(tr_u("Special thanks to") + ": ", True, self.color)
        self.text2 = self.font.render("Danubio R: https://github.com/deenbee", True, self.color)
        self.text3 = self.font.render("Pygame: https://www.pygame.org", True, self.color)
        self.text4 = self.font.render("Sound-Device: https://github.com/spatialaudio/python-sounddevice/", True, self.color)
        #self.text5 = self.font.render("Grok3 and Chat-Gpt", True, self.color)

        self.draw_donate(x, y + 70)

        self.screen.blit(self.text1, (x , y + 220))
        self.screen.blit(self.text2, (x , y + 250))
        self.screen.blit(self.text3, (x , y + 270))
        self.screen.blit(self.text4, (x , y + 290))
        #self.screen.blit(self.text5, (x , y + 310))

        pic = self.pygame.image.load("assets/images/bottlebeats.png")
        pic_rec = pic.get_rect(center=(x + 360, y + 150))
        self.screen.blit(pic, pic_rec)

    
    def draw_donate(self, x, y):
        """Donation button (opens PayPal in the browser) + the link as text."""
        pg = self.pygame
        self.donate_rect = pg.Rect(x, y, 190, 26)
        hover = self.donate_rect.collidepoint(pg.mouse.get_pos())
        pg.draw.rect(self.screen, (255, 196, 57) if hover else (240, 180, 40), self.donate_rect, border_radius=13)
        label = self.font_bold.render(tr_u("Donate with PayPal"), True, (0, 48, 135))
        self.screen.blit(label, label.get_rect(center=self.donate_rect.center))
        info = self.font.render(tr_u("Support the project") + ": paypal.me/dnbstartrek", True, (200, 200, 200))
        self.screen.blit(info, (x, y + 32))

    def handle_donate_click(self, pos):
        """True when the click was on the donate button (the browser opens)."""
        rect = getattr(self, "donate_rect", None)
        if rect is None or not rect.collidepoint(pos):
            return False
        import webbrowser
        try:
            webbrowser.open(DONATE_URL)
        except Exception as e:
            print(f"No se pudo abrir el navegador: {e}")
        return True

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