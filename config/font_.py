import pygame
import os

def load_font(size=20):
    
    """Carga una fuente TTF con pygame desde una ruta confiable"""

    # main.py changes the working directory to the app folder at startup
    project_root = os.getcwd()

    relative_path = os.path.join(project_root, "assets", "font", "Perfect_DOS_VGA437.ttf")

    try:
        if not os.path.isfile(relative_path):
            raise FileNotFoundError(f"No se encontró la fuente en: {relative_path}")
        font = pygame.font.Font(relative_path, size)
        print(f"✅ Fuente cargada correctamente: {relative_path}")
        return font
    except Exception as e:
        print(f"❌ No se pudo cargar la fuente desde {relative_path}: {e}")
        print("⚠️ Cargando fuente del sistema como alternativa (Arial).")
        return pygame.font.SysFont("Arial", size)



main_font = load_font()
# Fuentes
font = load_font(size=10)
font_small = load_font(size=9)
font_bold = load_font(size=11)
font_bold.set_bold(True)
font_bold2 = load_font(size=14)
font_bold2.set_bold(True)

font_arial = pygame.font.SysFont("Arial", 10)
font_arial2 = pygame.font.SysFont("Arial", 14)