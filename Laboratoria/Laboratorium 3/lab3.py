import sys
import random
from math import sin, cos, pi

import glfw
from OpenGL.GL import *

N = 28  #ile punktow ma kazda oś (u i v)

#tabliza wierzchołków [n * n * 3] i tablica kolorów [n * n * 3]
wierzcholkiTab = [[[0] * 3 for i in range(N)] for j in range(N)] #prezentacja s.12 - wierzcholki
koloryTab = [[[0] * 3 for i in range(N)] for j in range(N)] #prezentacja s.12      - kolory wierzcholkow

def przygotuj_jajo(): #policz punkty i kolory jajka
    #tablice wartości u i v: pierwsza wartosc 0.0, ostatnia 1.0
    u = [i / (N - 1) for i in range(N)]     #wysokosc jaja
    v = [i / (N - 1) for i in range(N)]     #obrot dookola jaja

    for i in range(N):
        for j in range(N):
            a = u[i]
            b = v[j]
            #wspolny fragment wzoru dla x i z
            f = -90 * a**5 + 225 * a**4 - 270 * a**3 + 180 * a**2 - 45 * a

            wierzcholkiTab[i][j][0] = f * cos(pi * b) #x (u,v) (f * cos)                    X
            wierzcholkiTab[i][j][1] = 160 * a**4 - 320 * a**3 + 160 * a**2 - 5 # y(u,v)     Y
            wierzcholkiTab[i][j][2] = f * sin(pi *b ) # z(u,v)                              Z
            #losowy kolor (losuje sie raz)
            koloryTab[i][j][0] = random.random()
            koloryTab[i][j][1] = random.random()
            koloryTab[i][j][2] = random.random()

def punkt(i,j):
                glColor3fv(koloryTab[i][j]) # 3 wartosci zmiennoprzecinkowe(f)  jako lista(v)   kolory tab = lista rgb
                glVertex3fv(wierzcholkiTab[i][j])

def jajko():
    glBegin(GL_TRIANGLES)
    for i in range (N - 1):
        for j in range( N - 1):
            punkt(i, j)
            punkt(i + 1, j)
            punkt(i, j + 1)

            punkt(i + 1, j)     #trojkat dopelniajacy ( do kwadratu )
            punkt( i + 1, j + 1)
            punkt(i, j + 1)
    glEnd()

def axes():     #funkcja ze slajdu 8 
    glBegin(GL_LINES)

    glColor3f(1.0, 0.0, 0.0)
    glVertex3f(-5.0, 0.0, 0.0)
    glVertex3f(5.0, 0.0, 0.0)

    glColor3f(0.0, 1.0, 0.0)
    glVertex3f(0.0, -5.0, 0.0)
    glVertex3f(0.0, 5.0, 0.0)

    glColor3f(0.0, 0.0, 1.0)
    glVertex3f(0.0, 0.0, -5.0)
    glVertex3f(0.0, 0.0, 5.0)

    glEnd()

def spin(angle):    #funkcja ze slajdu 9
    glRotatef(angle, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)
    glRotatef(angle, 0.0, 0.0, 1.0)

def startup():
    update_viewport(None, 400, 400)     #rozmiar okna 400x400
    glClearColor(0.0, 0.0, 0.0, 1.0)    #tlo czarne
    glEnable(GL_DEPTH_TEST)             #wlaczenie bufora glebi 
    przygotuj_jajo()                    #policz punkty i kolory jajka

def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT) #prezentacja slajd 8
    glLoadIdentity()
    axes()
    spin(time * 180 /3.1415)
    jajko()
    glFlush()

def update_viewport(window, szerokosc, wysokosc):
    if wysokosc == 0:
        wysokosc = 1
    aspect = szerokosc / wysokosc

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, szerokosc, wysokosc)
    glLoadIdentity()

    if szerokosc <= wysokosc:
        glOrtho(-7, 7, -7 / aspect, 7 / aspect, 7, -7)
    else:
        glOrtho(-7 * aspect, 7 * aspect, -7, 7, 7, -7)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
    if not glfw.init():
        sys.exit(-1)

    window = glfw.create_window(400, 400, "284413", None, None)
    if not window:
        glfw.terminate()
        sys.exit(-1)

    glfw.make_context_current(window)
    glfw.set_framebuffer_size_callback(window, update_viewport)
    glfw.swap_interval(1)

    startup()
    while not glfw.window_should_close(window):
        render(glfw.get_time())
        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()

main()
