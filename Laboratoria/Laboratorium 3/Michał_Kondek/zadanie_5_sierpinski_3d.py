import math
import random
import numpy as np
import glfw
from OpenGL.GL import *

POZIOM = 2  # Zakres 0..4. Na poziomie n powstaje 5**n ostrosłupów
SIATKA = False
OBROT = True
KAT_X, KAT_Y = 15.0, 25.0
ZAKRES = 9.0
TYTUL = '5 — ostrosłup Sierpińskiego 3D (5.0; PDF: zadanie 3.5)'
POMOC = ('Esc: koniec | Spacja: obrót/pauza | strzałki: obrót ręczny | Home: reset | '
         'N/B: rekurencja +/- | W: siatka/wypełnienie | H: pomoc')

def zbuduj_fraktal(poziom):
    if not 0 <= poziom <= 4:
        raise ValueError('Poziom rekurencji musi należeć do zakresu 0..4.')
    # Cztery narożniki kwadratowej podstawy i jeden wierzchołek górny
    baza = np.array([[-5., -4., -5.], [5., -4., -5.],
                     [5., -4., 5.], [-5., -4., 5.], [0., 5., 0.]])
    sciany = [(0, 1, 2), (0, 2, 3),  # podstawa: dwa trójkąty
              (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    trojkaty = []

    def podziel(punkty, n):
        if n == 0:
            for a, b, c in sciany:
                trojkaty.append([punkty[a], punkty[b], punkty[c]])
            return
        # Jednokładność 1/2 wokół każdego z pięciu wierzchołków
        for kotwica in punkty:
            podziel((punkty + kotwica) / 2, n - 1)

    podziel(baza, poziom)
    return np.asarray(trojkaty)


def rysuj_fraktal():
    glPolygonMode(GL_FRONT_AND_BACK, GL_LINE if SIATKA else GL_FILL)
    glBegin(GL_TRIANGLES)
    for trojkat in trojkaty:
        for x, y, z in trojkat:
            glColor3f((x + 5) / 10, (y + 4) / 9, (z + 5) / 10)
            glVertex3f(x, y, z)
    glEnd()
    glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)

def stan():
    return f'poziom={POZIOM}, ostrosłupy={5**POZIOM}, siatka={SIATKA}, obrót={OBROT}'

def spin(angle):
    # Kąt w stopniach
    glRotatef(angle, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)
    glRotatef(angle, 0.0, 0.0, 1.0)


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glRotatef(KAT_X, 1.0, 0.0, 0.0)
    glRotatef(KAT_Y, 0.0, 1.0, 0.0)
    spin(time * 180.0 / math.pi)  # Radiany na stopnie
    rysuj_fraktal()


def update_viewport(window, width, height):
    bok = min(width, height)
    glViewport((width - bok) // 2, (height - bok) // 2, bok, bok)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-ZAKRES, ZAKRES, -ZAKRES, ZAKRES, -20.0, 20.0)
    glMatrixMode(GL_MODELVIEW)


def klawisz(window, key, scancode, action, mods):
    global OBROT, KAT_X, KAT_Y, czas_obrotu, POZIOM, SIATKA, trojkaty
    if action != glfw.PRESS:
        return
    if key == glfw.KEY_ESCAPE:
        glfw.set_window_should_close(window, True)
    elif key == glfw.KEY_SPACE:
        OBROT = not OBROT
    elif key == glfw.KEY_LEFT:
        KAT_Y -= 10
    elif key == glfw.KEY_RIGHT:
        KAT_Y += 10
    elif key == glfw.KEY_UP:
        KAT_X -= 10
    elif key == glfw.KEY_DOWN:
        KAT_X += 10
    elif key == glfw.KEY_HOME:
        KAT_X, KAT_Y, czas_obrotu = 15.0, 25.0, 0.0
    elif key == glfw.KEY_H:
        print(POMOC)
    elif key in (glfw.KEY_N, glfw.KEY_B):
        POZIOM = max(0, min(4, POZIOM + (1 if key == glfw.KEY_N else -1)))
        trojkaty = zbuduj_fraktal(POZIOM)
    elif key == glfw.KEY_W:
        SIATKA = not SIATKA
    glfw.set_window_title(window, TYTUL + ' | ' + stan())
    print(stan())


trojkaty = zbuduj_fraktal(POZIOM)
czas_obrotu = 0.0
if not glfw.init():
    raise RuntimeError('Nie można uruchomić GLFW. Sprawdź sterownik karty graficznej.')
window = None
try:
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
    glfw.window_hint(glfw.DEPTH_BITS, 24)
    window = glfw.create_window(700, 700, TYTUL + ' | ' + stan(), None, None)
    if not window:
        raise RuntimeError('Nie można utworzyć okna OpenGL 2.1.')
    glfw.make_context_current(window)
    glfw.swap_interval(1)
    glfw.set_framebuffer_size_callback(window, update_viewport)
    glfw.set_key_callback(window, klawisz)
    glClearColor(0.035, 0.045, 0.065, 1.0)
    glEnable(GL_DEPTH_TEST)  # Poprawne przesłanianie powierzchni w 3D
    glDisable(GL_CULL_FACE)  # Bez oświetlenia i odrzucania ścian
    glShadeModel(GL_SMOOTH)
    glPointSize(2.0)
    update_viewport(window, *glfw.get_framebuffer_size(window))
    print(POMOC)
    poprzedni_czas = glfw.get_time()
    while not glfw.window_should_close(window):
        glfw.poll_events()
        teraz = glfw.get_time()
        if OBROT:
            czas_obrotu += (teraz - poprzedni_czas) * 0.4
        poprzedni_czas = teraz
        render(czas_obrotu)
        glfw.swap_buffers(window)
        if not OBROT:
            glfw.wait_events_timeout(0.02)
finally:
    if window:
        glfw.destroy_window(window)
    glfw.terminate()
