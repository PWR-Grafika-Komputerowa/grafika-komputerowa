#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

#parametry materiału i pierwszego źródła światła (baza)
mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

#zadanie na 3.0: parametry drugiego źródła światła (GL_LIGHT1)
light1_ambient = [0.0, 0.0, 0.1, 1.0]
light1_diffuse = [0.0, 0.5, 0.9, 1.0]
light1_specular = [1.0, 1.0, 1.0, 1.0]
light1_position = [0.0, 10.0, 0.0, 1.0]

#zadanie na 3.5: zmienne do dynamicznej zmiany składowych koloru GL_LIGHT0
color_components = [
    ("ambient", GL_AMBIENT, light_ambient),
    ("diffuse", GL_DIFFUSE, light_diffuse),
    ("specular", GL_SPECULAR, light_specular),
]
selected_component = 1  #0=ambient, 1=diffuse, 2=specular
selected_channel = 0    #0=R, 1=G, 2=B

#zadanie na 4.0: zmienne do poruszania źródłami światła myszą
theta0 = 0.0
phi0 = 0.0
theta1 = 180.0
phi1 = 30.0
light_R = 6.0
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0

#zadanie na 4.5: tablice wierzchołków i wektorów normalnych jajka
EGG_N = 20
egg_vertices = []
egg_normals = []

#zadanie na 5.0: widoczność wektorów normalnych
show_normals = True

#zadanie na 3.0: konfiguracja i włączenie drugiego źródła światła (GL_LIGHT1)
def setup_light1():
    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)
    glEnable(GL_LIGHT1)


#zadanie na 3.5: obsługa klawiatury do zmiany składowych koloru GL_LIGHT0
def handle_color_keys(key):
    global selected_component, selected_channel

    if key == GLFW_KEY_C:
        selected_component = (selected_component + 1) % len(color_components)
        name, _, values = color_components[selected_component]
        print(f"składowa: {name} = {[round(v, 1) for v in values]}")
    elif key == GLFW_KEY_R:
        selected_channel = 0
        print("kanał: R")
    elif key == GLFW_KEY_G:
        selected_channel = 1
        print("kanał: G")
    elif key == GLFW_KEY_B:
        selected_channel = 2
        print("kanał: B")
    elif key in (GLFW_KEY_UP, GLFW_KEY_EQUAL):
        name, gl_param, values = color_components[selected_component]
        values[selected_channel] = min(1.0, round(values[selected_channel] + 0.1, 1))
        glLightfv(GL_LIGHT0, gl_param, values)
        print(f"GL_LIGHT0 {name}: {[round(v, 1) for v in values]}")
    elif key in (GLFW_KEY_DOWN, GLFW_KEY_MINUS):
        name, gl_param, values = color_components[selected_component]
        values[selected_channel] = max(0.0, round(values[selected_channel] - 0.1, 1))
        glLightfv(GL_LIGHT0, gl_param, values)
        print(f"GL_LIGHT0 {name}: {[round(v, 1) for v in values]}")


#zadanie na 4.0: poruszanie źródłami światła myszą i ich wizualizacja sferą z linii
def draw_light_gizmo():
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)


def update_and_draw_lights():
    global theta0, phi0, theta1, phi1, delta_x, delta_y

    if left_mouse_button_pressed:
        theta0 = (theta0 + delta_x * pix2angle) % 360.0
        phi0 = (phi0 + delta_y * pix2angle) % 360.0

    if right_mouse_button_pressed:
        theta1 = (theta1 + delta_x * pix2angle) % 360.0
        phi1 = (phi1 + delta_y * pix2angle) % 360.0

    delta_x = 0
    delta_y = 0

    #położenie i wizualizacja GL_LIGHT0
    t0, p0 = math.radians(theta0), math.radians(phi0)
    xs0 = light_R * math.cos(t0) * math.cos(p0)
    ys0 = light_R * math.sin(p0)
    zs0 = light_R * math.sin(t0) * math.cos(p0)

    glPushMatrix()
    glTranslatef(xs0, ys0, zs0)
    glLightfv(GL_LIGHT0, GL_POSITION, [0.0, 0.0, 0.0, 1.0])
    draw_light_gizmo()
    glPopMatrix()

    #położenie i wizualizacja GL_LIGHT1 (jeśli włączone w zadaniu na 3.0)
    if glIsEnabled(GL_LIGHT1):
        t1, p1 = math.radians(theta1), math.radians(phi1)
        xs1 = light_R * math.cos(t1) * math.cos(p1)
        ys1 = light_R * math.sin(p1)
        zs1 = light_R * math.sin(t1) * math.cos(p1)

        glPushMatrix()
        glTranslatef(xs1, ys1, zs1)
        glLightfv(GL_LIGHT1, GL_POSITION, [0.0, 0.0, 0.0, 1.0])
        draw_light_gizmo()
        glPopMatrix()


#zadanie na 4.5: generowanie wierzchołków i surowych wektorów normalnych jajka
def build_egg_model(n):
    vertices = [[None] * n for _ in range(n)]
    normals = [[None] * n for _ in range(n)]

    for i in range(n):
        u = i / (n - 1)
        for j in range(n):
            v = j / (n - 1)

            poly_u = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
            x = poly_u * math.cos(math.pi * v)
            y = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
            z = poly_u * math.sin(math.pi * v)
            vertices[i][j] = (x, y, z)

            d_poly_u = -450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45
            neg_poly_u = 90 * u**5 - 225 * u**4 + 270 * u**3 - 180 * u**2 + 45 * u

            xu = d_poly_u * math.cos(math.pi * v)
            xv = math.pi * neg_poly_u * math.sin(math.pi * v)
            yu = 640 * u**3 - 960 * u**2 + 320 * u
            yv = 0.0
            zu = d_poly_u * math.sin(math.pi * v)
            zv = -math.pi * neg_poly_u * math.cos(math.pi * v)

            nx = yu * zv - zu * yv
            ny = zu * xv - xu * zv
            nz = xu * yv - yu * xv

            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length > 1e-6:
                nx /= length
                ny /= length
                nz /= length
            normals[i][j] = (nx, ny, nz)

    return vertices, normals


def draw_egg():
    glBegin(GL_TRIANGLES)
    for i in range(EGG_N - 1):
        for j in range(EGG_N - 1):
            p00, p10 = egg_vertices[i][j], egg_vertices[i + 1][j]
            p01, p11 = egg_vertices[i][j + 1], egg_vertices[i + 1][j + 1]
            n00, n10 = egg_normals[i][j], egg_normals[i + 1][j]
            n01, n11 = egg_normals[i][j + 1], egg_normals[i + 1][j + 1]

            glNormal3f(*n00)
            glVertex3f(*p00)
            glNormal3f(*n10)
            glVertex3f(*p10)
            glNormal3f(*n01)
            glVertex3f(*p01)

            glNormal3f(*n10)
            glVertex3f(*p10)
            glNormal3f(*n11)
            glVertex3f(*p11)
            glNormal3f(*n01)
            glVertex3f(*p01)
    glEnd()


#zadanie na 5.0: poprawa normalnych (druga połowa + bieguny) oraz wizualizacja
def fix_egg_normals(normals):
    n = len(normals)
    for i in range(n):
        u = i / (n - 1)
        for j in range(n):
            nx, ny, nz = normals[i][j]
            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length < 1e-6:
                normals[i][j] = (0.0, 1.0, 0.0) if abs(u - 0.5) < 1e-6 else (0.0, -1.0, 0.0)
            elif u > 0.5:
                normals[i][j] = (-nx, -ny, -nz)


def draw_egg_normals():
    glDisable(GL_LIGHTING)
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    for i in range(EGG_N):
        for j in range(EGG_N):
            x, y, z = egg_vertices[i][j]
            nx, ny, nz = egg_normals[i][j]
            glVertex3f(x, y, z)
            glVertex3f(x + nx, y + ny, z + nz)
    glEnd()
    glEnable(GL_LIGHTING)

def startup():
    global egg_vertices, egg_normals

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

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    #zadanie na 3.0
    setup_light1()

    #zadanie na 4.5
    # egg_vertices, egg_normals = build_egg_model(EGG_N)

    #zadanie na 5.0
    # if egg_normals:
        # fix_egg_normals(egg_normals)


def shutdown():
    pass


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    #zadanie na 4.0
    update_and_draw_lights()

    #zadanie na 4.5
    # if egg_vertices:
    #     draw_egg()

    #     #zadanie na 5.0
    #     if show_normals:
    #         draw_egg_normals()
    # else:
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluSphere(quadric, 3.0, 10, 10)
    gluDeleteQuadric(quadric)

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    if width == 0:
        width = 1
    if height == 0:
        height = 1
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
    global show_normals

    if action != GLFW_PRESS:
        return

    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)

    #zadanie na 3.5: zmiana skladowych koloru światła klawiaturą (c, r/g/b, strzałki)
    handle_color_keys(key)

    #zadanie na 5.0: ukrywanie/pokazywanie normalne klawiszem n
    if key == GLFW_KEY_N:
        show_normals = not show_normals
        print(f"wektory normalne: {'włączone' if show_normals else 'wyłączone'}")


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == GLFW_PRESS else 0
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = 1 if action == GLFW_PRESS else 0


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
