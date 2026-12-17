#!/usr/bin/env python3
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

from PIL import Image
from math import sin, cos, pi, sqrt

ZADANIE = "5_0"

viewer = [0.0, 0.0, 10.0]

theta = 0.0
pix2angle = 1.0

left_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0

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

#==============
# ZMIENNE ZADEKLAROWANE na potrzeby zadan
# =================
show_walls = True
image1 = False
image2 = False
first_texture = True
N = 31
tab_egg = []
tab_egg_normals = []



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

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_CULL_FACE)
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    image = Image.open("moja_tekstura.tga")

    glTexImage2D(
        GL_TEXTURE_2D, 0, 3, image.size[0], image.size[1], 0,
        GL_RGB, GL_UNSIGNED_BYTE, image.tobytes("raw", "RGB", 0, -1)
    )


def shutdown():
    pass


def render(time):
    global theta

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)

    glBegin(GL_TRIANGLES)
    glTexCoord2f(0.0, 0.0)
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 0.0)
    glVertex3f(5.0, -5.0, 0.0)
    glTexCoord2f(0.5, 1.0)
    glVertex3f(0.0, 5.0, 0.0)
    glEnd()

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


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global mouse_x_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT and action == GLFW_PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0

# ==============================
# ======= ZAD 3.0 ============
# =============================
def render3_0(time):
    global theta

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)

    glBegin(GL_TRIANGLES)
    glTexCoord2f(0.0, 0.0)
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 0.0)
    glVertex3f(5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 1.0)  # prawy gorny
    glVertex3f(5.0, 5.0, 0.0)

    ## drugi trojkat
    glTexCoord2f(0.0, 0.0)  # lewy dolny
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 1.0)  # prawy gorny
    glVertex3f(5.0, 5.0, 0.0)
    glTexCoord2f(0.0, 1.0)  # lewy gorny
    glVertex3f(-5.0, 5.0, 0.0)
    glEnd()

    glFlush()

#=======================
# ======= ZADANIE 3_5
#======================
def keyboard_key_callback3_5(window, key, scancode, action, mods):
    global show_walls
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    if key == GLFW_KEY_S and action == GLFW_PRESS:
        show_walls = not show_walls

def render3_5(time):
    global theta

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)
    #odwrocenie trojkata 1
    glBegin(GL_TRIANGLES)
    glTexCoord2f(0.0, 0.0)  # lewo = 0, gora = 1
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 1.0)
    glVertex3f(5.0, 5.0, 0.0)
    glTexCoord2f(1.0, 0.0)
    glVertex3f(5.0, -5.0, 0.0)

    ## odwrocenie trojkata 2
    glTexCoord2f(0.0, 0.0)  # lewy dolny
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(0.0, 1.0)  # lewy gorny
    glVertex3f(-5.0, 5.0, 0.0)
    glTexCoord2f(1.0, 1.0)  # prawy gorny
    glVertex3f(5.0, 5.0, 0.0)

    # sciana dolna
    glTexCoord2f(0.0, 0.0)  # lewy dolny
    glVertex3f(-5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 0.0)  # prawy dolny
    glVertex3f(5.0, -5.0, 0.0)
    glTexCoord2f(0.5, 0.5)  # czubek
    glVertex3f(0.0, 0.0, 5.0)

    # sciana prawa
    glTexCoord2f(1.0, 0.0)  # prawy dolny
    glVertex3f(5.0, -5.0, 0.0)
    glTexCoord2f(1.0, 1.0)  # prawy gorny
    glVertex3f(5.0, 5.0, 0.0)
    glTexCoord2f(0.5, 0.5)  # czubek
    glVertex3f(0.0, 0.0, 5.0)

    # sciana gorna
    glTexCoord2f(1.0, 1.0)  # prawy gorny
    glVertex3f(5.0, 5.0, 0.0)
    glTexCoord2f(0.0, 1.0)  # lewy gorny
    glVertex3f(-5.0, 5.0, 0.0)
    glTexCoord2f(0.5, 0.5)  # czubek
    glVertex3f(0.0, 0.0, 5.0)

    # sciana lewa
    if show_walls:
        glTexCoord2f(0.0, 1.0)  # lewy gorny
        glVertex3f(-5.0, 5.0, 0.0)
        glTexCoord2f(0.0, 0.0)  # lewy dolny
        glVertex3f(-5.0, -5.0, 0.0)
        glTexCoord2f(0.5, 0.5)  # czubek
        glVertex3f(0.0, 0.0, 5.0)
    glEnd()
    glFlush()


#============================
#=========ZADANIE 4.5=========
#=============================

def load_texture(image):
    glTexImage2D(
        GL_TEXTURE_2D,0,3,image.size[0], image.size[1], 0,
        GL_RGB, GL_UNSIGNED_BYTE, image.tobytes("raw", "RGB", 0, -1)
    )

def startup4_5():
    global image1, image2
    startup()
    image1 = Image.open("tekstura.tga")
    image2 = Image.open("moja_tekstura.tga")
    load_texture(image1)

def keyboard_key_callback4_5(window, key, scancode, action, mods):
    global first_texture
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    if key == GLFW_KEY_T and action == GLFW_PRESS:
        first_texture = not first_texture
        if (first_texture):
            load_texture(image1)

        else:
            load_texture(image2)

#=======================
#==========ZADANIE 5.0==========
#===========================
def egg_point(u, v):
    a = -90*u**5 + 225*u**4 - 270*u**3 + 180*u**2 - 45*u
    return (a * cos(pi*v),
            160*u**4 - 320*u**3 + 160*u**2 - 5,
            a * sin(pi*v))

def egg_normal(u,v):
    p = 450 * u ** 4 - 900 * u ** 3 + 810 * u ** 2 - 360 * u + 45
    q = 90 * u ** 5 - 225 * u ** 4 + 270 * u ** 3 - 180 * u ** 2 + 45 * u

    xu = -p * cos(pi * v)
    xv = pi * q * sin(pi * v)
    yu = 640 * u ** 3 - 960 * u ** 2 + 320 * u
    yv = 0.0
    zu = -p * sin(pi * v)
    zv = -pi * q * cos(pi * v)

    nx = yu * zv - zu * yv
    ny = zu * xv - xu * zv
    nz = xu * yv - yu * xv

    length = sqrt(nx * nx + ny * ny + nz * nz)
    if length < 1e-9:
        if u < 0.25 or u > 0.75:
            return (0.0, -1.0, 0.0)
        return (0.0, 1.0, 0.0)
    return (nx / length, ny / length, nz / length)

def startup5_0():
    startup4_5()
    tab_egg.clear()
    tab_egg_normals.clear()
    for i in range(N):
        u = i / (N - 1)
        row_p = []
        row_n = []
        for j in range(N):
            v = j / (N - 1)
            n = egg_normal(u, v)
            if u > 0.5 and i != N - 1:
                n = (-n[0], -n[1], -n[2])
            row_p.append(egg_point(u, v))
            row_n.append(n)
        tab_egg.append(row_p)
        tab_egg_normals.append(row_n)

def egg_vertex(i, j, first_half):
    u = i / (N - 1)
    v = j / (N - 1)
    if first_half:
        glTexCoord2f(1 - v / 2, 2 * u)
    else:
        glTexCoord2f(0.5 - v / 2, 2 - 2 * u)
    glNormal3fv(tab_egg_normals[i][j])
    glVertex3fv(tab_egg[i][j])

def render5_0(time):
    global theta

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            if i < N // 2:
                egg_vertex(i, j, True)
                egg_vertex(i + 1, j, True)
            else:
                egg_vertex(i + 1, j, False)
                egg_vertex(i, j, False)
        glEnd()

    glFlush()

LISTA_zadan = {
    "orig": (startup, render,    keyboard_key_callback, mouse_motion_callback, mouse_button_callback),
    "3_0":  (startup, render3_0, keyboard_key_callback, mouse_motion_callback, mouse_button_callback),
    "3_5": (startup, render3_5, keyboard_key_callback3_5, mouse_motion_callback, mouse_button_callback),
    "4_5": (startup4_5, render3_5,    keyboard_key_callback4_5, mouse_motion_callback, mouse_button_callback),
    "5_0": (startup5_0, render5_0, keyboard_key_callback4_5, mouse_motion_callback, mouse_button_callback),
}



def main():
    startup_fn, render_fn, key_cb, motion_cb, button_cb = LISTA_zadan[ZADANIE]

    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, __file__, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, key_cb)
    glfwSetCursorPosCallback(window, motion_cb)
    glfwSetMouseButtonCallback(window, button_cb)
    glfwSwapInterval(1)

    startup_fn()
    while not glfwWindowShouldClose(window):
        render_fn(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()



if __name__ == '__main__':
    main()