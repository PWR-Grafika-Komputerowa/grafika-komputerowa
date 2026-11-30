import math
import random
import numpy as np
import glfw
from OpenGL.GL import *

N = 41  # Nieparzyste: 11..101 w sterowaniu; oba końce [0,1] są próbkowane
SEED = 1
OBROT = True
KAT_X, KAT_Y = 15.0, 25.0
ZAKRES = 7.5
TYTUL = '2 — jajko: GL_LINES (3.5)'
POMOC = ('Esc: koniec | Spacja: obrót/pauza | strzałki: obrót ręczny | Home: reset | '
         'N/B: gęstość +/- | R: nowe kolory | H: pomoc')

def zbuduj_jajko(n, seed):
    """N x N x 3 współrzędne oraz raz wylosowane kolory wierzchołków."""
    if n < 3 or n % 2 == 0:
        raise ValueError('Wybierz nieparzyste N >= 3, aby próbka u=0.5 była biegunem.')
    tab = np.zeros((n, n, 3), dtype=float)
    kolory = np.zeros((n, n, 3), dtype=float)
    u = np.linspace(0.0, 1.0, n)  # Włącznie z OBU końcami przedziału
    v = np.linspace(0.0, 1.0, n)
    rng = random.Random(seed)
    for i in range(n):
        t = u[i]
        promien = -90*t**5 + 225*t**4 - 270*t**3 + 180*t**2 - 45*t
        wysokosc = 160*t**4 - 320*t**3 + 160*t**2 - 5
        for j in range(n):
            tab[i, j] = (promien * math.cos(math.pi * v[j]),
                         wysokosc, promien * math.sin(math.pi * v[j]))
            kolory[i, j] = (rng.random(), rng.random(), rng.random())

    # Kilka indeksów opisuje te same punkty powierzchni
    tab[0, :] = tab[-1, :] = (0.0, -5.0, 0.0)
    tab[n // 2, :] = (0.0, 5.0, 0.0)
    kolory[0, :] = kolory[-1, :] = kolory[0, 0].copy()
    kolory[n // 2, :] = kolory[n // 2, 0].copy()
    # Dla tego wzoru (u,1) i (1-u,0) to ten sam punkt: odwracamy i
    tab[:, -1] = tab[::-1, 0].copy()
    kolory[:, -1] = kolory[::-1, 0].copy()
    return tab, kolory


def wierzcholek(i, j):
    glColor3fv(kolory[i, j])
    glVertex3fv(tab[i, j])

def rysuj_jajko():
    glColor3f(0.35, 0.85, 1.0)
    glBegin(GL_LINES)
    # Warunki są sprawdzane osobno, aby nie pominąć ostatniego wiersza/kolumny
    for i in range(N):
        for j in range(N):
            if i + 1 < N:
                glVertex3fv(tab[i, j])
                glVertex3fv(tab[i + 1, j])
            if j + 1 < N:
                glVertex3fv(tab[i, j])
                glVertex3fv(tab[i, j + 1])
    glEnd()

def stan():
    return f'N={N}, seed={SEED}, obrót={OBROT}'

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
    rysuj_jajko()


def update_viewport(window, width, height):
    bok = min(width, height)
    glViewport((width - bok) // 2, (height - bok) // 2, bok, bok)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-ZAKRES, ZAKRES, -ZAKRES, ZAKRES, -20.0, 20.0)
    glMatrixMode(GL_MODELVIEW)


def klawisz(window, key, scancode, action, mods):
    global OBROT, KAT_X, KAT_Y, czas_obrotu, N, SEED, tab, kolory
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
        N = max(11, min(101, N + (10 if key == glfw.KEY_N else -10)))
        tab, kolory = zbuduj_jajko(N, SEED)
    elif key == glfw.KEY_R:
        SEED += 1
        tab, kolory = zbuduj_jajko(N, SEED)
    glfw.set_window_title(window, TYTUL + ' | ' + stan())
    print(stan())



tab, kolory = zbuduj_jajko(N, SEED)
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
    glEnable(GL_DEPTH_TEST)  # Poprawne przesłanianie powierzchni w 3D.
    glDisable(GL_CULL_FACE)  # Bez oświetlenia i odrzucania ścian.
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
