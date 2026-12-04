#!/usr/bin/env python3
import sys
import math
import numpy

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

viewer = [0.0, 0.0, 10.0]

theta_light_0 = 0.0  # kąt obrotu światła wokół osi Y
phi_light_0 = 0.0   # kąt obrotu światła wokół osi X
theta_light_1 = 0.0
phi_light_1 = 0.0
theta = 0.0
pix2angle = 1.0
moving_light = 0    # tryb poruszania światłem

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0
mouse_y_pos_old = 0
delta_y = 0

center_x = 0.0      # ruch kamerą w osi x
center_y = 0.0      # ruch kamerą w osi y
center_z = 0.0      # ruch kamerą w osi z

def x_s(R,theta,phi):
    return R*math.cos(theta*(math.pi/180))*math.cos(phi*(math.pi/180))

def y_s(R,phi):
    return R*math.sin(phi*(math.pi/180))

def z_s(R,theta,phi):
    return R*math.sin(theta*(math.pi/180))*math.cos(phi*(math.pi/180))

def normal(u, v):
    # pochodne cząstkowe względem u
    x_u = (-450*u**4 + 900*u**3 - 810*u**2 + 360*u - 45) * math.cos(math.pi*v)

    y_u = 640*u**3 - 960*u**2 + 320*u

    z_u = (-450*u**4 + 900*u**3 - 810*u**2 + 360*u - 45) * math.sin(math.pi*v)

    # pochodne cząstkowe względem v
    x_v = math.pi * (90*u**5 - 225*u**4 + 270*u**3 - 180*u**2 + 45*u) * math.sin(math.pi*v)

    y_v = 0.0

    z_v = -math.pi * (90*u**5 - 225*u**4 + 270*u**3 - 180*u**2 + 45*u) * math.cos(math.pi*v)

    # iloczyn wektorowy pochodnych
    N_x = y_u*z_v - y_v*z_u
    N_y = z_u*x_v - x_u*z_v
    N_z = x_u*y_v - y_u*x_v

    # odwrócenie normalnych na pierwszej połowie jajka
    if u > 0.5:
        N_x = -N_x
        N_y = -N_y
        N_z = -N_z

    # normalizacja
    length = math.sqrt(N_x**2 + N_y**2 + N_z**2)

    if length == 0:
        return [0.0, 0.0, 0.0]

    return [N_x/length, N_y/length, N_z/length]

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_color_parameter = 0 # parametr zmiany składowych światła
light_change_mode = 0 # sposób zmiany wartości składowej światła
light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

# inny kolor i inne polożenie drugiego koloru
light_ambient_1 = [0.1, 0.0, 0.0, 1.0]
light_diffuse_1 = [0.8, 0.0, 0.0, 1.0]
light_specular_1 = [1.0, 1.0, 1.0, 1.0]
light_position_1 = [5.0, 10.0, 2.0, 1.0]

N_vertex = 15   # globalne zdefiniowanie liczby wierzcholkow jajka (N**2)

def x(u,v):
    return (-90*u**5+225*u**4-270*u**3+180*u**2-45*u)*math.cos(math.pi*v)

def y(u,v):
    return 160*u**4-320*u**3+160*u**2-5

def z(u,v):
    return (-90*u**5+225*u**4-270*u**3+180*u**2-45*u)*math.sin(math.pi*v)

def eggVertex(tab, N):      # wyznaczanie wspolrzednych punktow dla modelu jajka
    for u in range(N):
        for v in range(N):
            tab[u,v,0] = x(u/(N-1),v/(N-1))     # wartosc x
            tab[u,v,1] = y(u/(N-1),v/(N-1))     # wartosc y
            tab[u,v,2] = z(u/(N-1),v/(N-1))     # wartosc z

def Egg(N):                 # budowanie modelu jajka z trojkatow (N**2)
    tab = numpy.zeros((N, N, 3))
    normals = numpy.zeros((N, N, 3))

    eggVertex(tab, N)

    # obliczenie wektorów normalnych dla wszystkich wierzchołków
    for u in range(N):
        for v in range(N):
            normals[u, v] = normal(u/(N-1), v/(N-1))

    glBegin(GL_TRIANGLES)

    for u in range(N-1):
        for v in range(N-1):

            glNormal3fv(normals[u,v])
            glVertex3fv(tab[u,v])
            glNormal3fv(normals[u+1,v])
            glVertex3fv(tab[u+1,v])
            glNormal3fv(normals[u,v+1])
            glVertex3fv(tab[u,v+1])

            glNormal3fv(normals[u+1,v+1])
            glVertex3fv(tab[u+1,v+1])
            glNormal3fv(normals[u+1,v])
            glVertex3fv(tab[u+1,v])
            glNormal3fv(normals[u,v+1])
            glVertex3fv(tab[u,v+1])
    glEnd()

def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    # drugie źródło światła
    glLightfv(GL_LIGHT1, GL_AMBIENT, light_ambient_1)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light_diffuse_1)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light_specular_1)
    glLightfv(GL_LIGHT1, GL_POSITION, light_position_1)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)
    glEnable(GL_NORMALIZE)

def shutdown():
    pass


def render(time):
    global theta
    global theta_light_0
    global phi_light_0
    global theta_light_1
    global phi_light_1
    global light_position
    global light_position_1

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        if moving_light == 0:
            theta += delta_x * pix2angle
        elif moving_light == 1:
            theta_light_0 += delta_x * pix2angle
            phi_light_0 += delta_y * pix2angle
        elif moving_light == 2:
            theta_light_1 += delta_x * pix2angle
            phi_light_1 += delta_y * pix2angle

    theta_light_0 %= 360
    theta_light_1 %= 360
    phi_light_0 = max(-90, min(90, phi_light_0))
    phi_light_1 = max(-90, min(90, phi_light_1))

    # pierwsze światło
    R0 = math.sqrt(sum(v*v for v in light_position[:3]))

    light_position[0] = x_s(R0, theta_light_0, phi_light_0)
    light_position[1] = y_s(R0, phi_light_0)
    light_position[2] = z_s(R0, theta_light_0, phi_light_0)

    # drugie światło
    R1 = math.sqrt(sum(v*v for v in light_position_1[:3]))

    light_position_1[0] = x_s(R1, theta_light_1, phi_light_1)
    light_position_1[1] = y_s(R1, phi_light_1)
    light_position_1[2] = z_s(R1, theta_light_1, phi_light_1)

    glRotatef(theta, 0.0, 1.0, 0.0)

    Egg(N_vertex)

    # ustawienie pozycji źródeł światła
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)
    glLightfv(GL_LIGHT1, GL_POSITION, light_position_1)

    # wizualizacja światła pierwszego
    glPushMatrix()
    glTranslatef(light_position[0], light_position[1], light_position[2])
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glPopMatrix()

    # wizualizacja światła drugiego
    glPushMatrix()
    glTranslatef(light_position_1[0], light_position_1[1], light_position_1[2])
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glPopMatrix()

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    pix2angle = 360.0 / width

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(70, 1.0, 0.1, 300.0)

    if width <= height:
        glViewport(0, int((height - width) / 2), width, width)
    else:
        glViewport(int((width - height) / 2), 0, height, height)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def keyboard_key_callback(window, key, scancode, action, mods):
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)

    # dynamiczna zmiana składowych koloru światła
    global light_ambient, light_diffuse, light_specular, light_color_parameter, light_change_mode, moving_light

    # klawisz 0 - wypisanie bieżących wartości w konsoli
    # klawisz 1 - modyfikacja zmiennej light_ambient
    # klawisz 2 - modyfikacja zmiennej light_diffuse
    # klawisz 3 - modyfikacja zmiennej light_specular
    if key == GLFW_KEY_0 and action == GLFW_PRESS:
        print(f"light_ambient = {light_ambient}; light_diffuse = {light_diffuse}; light_specular = {light_specular}")
    if key == GLFW_KEY_1 and action == GLFW_PRESS:
        light_color_parameter = 1
        print("Wybrano modyfikacje składowej: light_ambient")
    if key == GLFW_KEY_2 and action == GLFW_PRESS:
        light_color_parameter = 2
        print("Wybrano modyfikacje składowej: light_diffuse")
    if key == GLFW_KEY_3 and action == GLFW_PRESS:
        light_color_parameter = 3
        print("Wybrano modyfikacje składowej: light_specular")

    # klawisz Q - modyfikacja pierwszej wartości wektora
    # klawisz W - modyfikacja drugiej wartości wektora
    # klawisz E - modyfikacja trzeciej wartości wektora
    # klawisz R - modyfikacja pierwszej, drugiej i trzeciej wartości wektora
    if key == GLFW_KEY_Q and action == GLFW_PRESS:
        light_change_mode = 1
        print("Wybrano modyfikacje pozycji: [X, 0, 0, 0]")
    if key == GLFW_KEY_W and action == GLFW_PRESS:
        light_change_mode = 2
        print("Wybrano modyfikacje pozycji: [0, X, 0, 0]")
    if key == GLFW_KEY_E and action == GLFW_PRESS:
        light_change_mode = 3
        print("Wybrano modyfikacje pozycji: [0, 0, X, 0]")
    if key == GLFW_KEY_R and action == GLFW_PRESS:
        light_change_mode = 0
        print("Wybrano modyfikacje pozycji: [X, X, X, 0]")

    # klawisz strzałka w górę - modyfikacja wartości o 0.1 w górę
    if key == GLFW_KEY_UP and action == GLFW_RELEASE:

        if light_color_parameter == 1:
            if light_change_mode == 0:
                light_ambient[0] += 0.1
                light_ambient[1] += 0.1
                light_ambient[2] += 0.1
            if light_change_mode == 1:
                light_ambient[0] += 0.1
            if light_change_mode == 2:
                light_ambient[1] += 0.1
            if light_change_mode == 3:
                light_ambient[2] += 0.1

        if light_color_parameter == 2:
            if light_change_mode == 0:
                light_diffuse[0] += 0.1
                light_diffuse[1] += 0.1
                light_diffuse[2] += 0.1
            if light_change_mode == 1:
                light_diffuse[0] += 0.1
            if light_change_mode == 2:
                light_diffuse[1] += 0.1
            if light_change_mode == 3:
                light_diffuse[2] += 0.1

        if light_color_parameter == 3:
            if light_change_mode == 0:
                light_specular[0] += 0.1
                light_specular[1] += 0.1
                light_specular[2] += 0.1
            if light_change_mode == 1:
                light_specular[0] += 0.1
            if light_change_mode == 2:
                light_specular[1] += 0.1
            if light_change_mode == 3:
                light_specular[2] += 0.1

    # klawisz strzałka w dół - modyfikacja wartości o 0.1 w dół
    if key == GLFW_KEY_DOWN and action == GLFW_RELEASE:

        if light_color_parameter == 1:
            if light_change_mode == 0:
                light_ambient[0] -= 0.1
                light_ambient[1] -= 0.1
                light_ambient[2] -= 0.1
            if light_change_mode == 1:
                light_ambient[0] -= 0.1
            if light_change_mode == 2:
                light_ambient[1] -= 0.1
            if light_change_mode == 3:
                light_ambient[2] -= 0.1

        if light_color_parameter == 2:
            if light_change_mode == 0:
                light_diffuse[0] -= 0.1
                light_diffuse[1] -= 0.1
                light_diffuse[2] -= 0.1
            if light_change_mode == 1:
                light_diffuse[0] -= 0.1
            if light_change_mode == 2:
                light_diffuse[1] -= 0.1
            if light_change_mode == 3:
                light_diffuse[2] -= 0.1

        if light_color_parameter == 3:
            if light_change_mode == 0:
                light_specular[0] -= 0.1
                light_specular[1] -= 0.1
                light_specular[2] -= 0.1
            if light_change_mode == 1:
                light_specular[0] -= 0.1
            if light_change_mode == 2:
                light_specular[1] -= 0.1
            if light_change_mode == 3:
                light_specular[2] -= 0.1

    # minimalna i maksymalna wartość składowej koloru
    light_ambient[0] = max(0.0, min(1.0, light_ambient[0]))
    light_ambient[1] = max(0.0, min(1.0, light_ambient[1]))
    light_ambient[2] = max(0.0, min(1.0, light_ambient[2]))

    light_diffuse[0] = max(0.0, min(1.0, light_diffuse[0]))
    light_diffuse[1] = max(0.0, min(1.0, light_diffuse[1]))
    light_diffuse[2] = max(0.0, min(1.0, light_diffuse[2]))

    light_specular[0] = max(0.0, min(1.0, light_specular[0]))
    light_specular[1] = max(0.0, min(1.0, light_specular[1]))
    light_specular[2] = max(0.0, min(1.0, light_specular[2]))

    # dynamiczna zmiana składowych kolorów
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)

    # klawisz A - Obracanie kamerą
    # klawisz S - Poruszanie pierwszym światłem
    # klawisz D - Poruszanie drugim światłem
    if key == GLFW_KEY_A and action == GLFW_PRESS:
        moving_light = 0
        print("Wybrano obracanie kamery")
    if key == GLFW_KEY_S and action == GLFW_PRESS:
        moving_light = 1
        print("Wybrano poruszanie pierwszym światłem")
    if key == GLFW_KEY_D and action == GLFW_PRESS:
        moving_light = 2
        print("Wybrano poruszanie drugim światłem")

def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global mouse_x_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    # ruch myszy w osi Y
    global delta_y
    global mouse_y_pos_old

    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT and action == GLFW_PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0


def main():
    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, __file__, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
    glfwSetCursorPosCallback(window, mouse_motion_callback)
    glfwSetMouseButtonCallback(window, mouse_button_callback)
    glfwSwapInterval(1)

    startup()
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()
