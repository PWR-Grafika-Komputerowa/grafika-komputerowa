#!/usr/bin/env python3
import sys
import math

import numpy

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

theta = 90.0
phi = 0.0
theta1 = 0.0
phi1 = 0.0
R = 7.0

show_normals = False

N = 21
tab = numpy.zeros((N, N, 3))
normals = numpy.zeros((N, N, 3))
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0
mouse_y_pos_old = 0
delta_y = 0

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

light1_ambient = [0.0, 0.0, 0.1, 1.0]
light1_diffuse = [0.0, 0.0, 0.8, 1.0]
light1_specular = [1.0, 1.0, 1.0, 1.0]
light1_position = [10.0, 0.0, 0.0, 1.0]

selected = 0

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001


def normal(u, v):
    r = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
    r_u = -450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45

    x_u = r_u * math.cos(math.pi * v)
    x_v = -math.pi * r * math.sin(math.pi * v)
    y_u = 640 * u**3 - 960 * u**2 + 320 * u
    y_v = 0
    z_u = r_u * math.sin(math.pi * v)
    z_v = math.pi * r * math.cos(math.pi * v)

    n = numpy.array([y_u * z_v - z_u * y_v,
                     z_u * x_v - x_u * z_v,
                     x_u * y_v - y_u * x_v])

    length = numpy.linalg.norm(n)
    if length > 0.000001:
        n = n / length

    if u > 0.5:
        n = -n

    if u == 0 or u == 1:
        n = numpy.array([0.0, -1.0, 0.0])
    if u == 0.5:
        n = numpy.array([0.0, 1.0, 0.0])
    return n


def point(i, j):
    glNormal3f(normals[i][j][0], normals[i][j][1], normals[i][j][2])
    glVertex3f(tab[i][j][0], tab[i][j][1], tab[i][j][2])


def egg():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            point(i, j)
            point(i + 1, j)
            point(i, j + 1)

            point(i + 1, j)
            point(i + 1, j + 1)
            point(i, j + 1)
    glEnd()


def draw_normals():
    glDisable(GL_LIGHTING)
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            glVertex3f(tab[i][j][0], tab[i][j][1], tab[i][j][2])
            glVertex3f(tab[i][j][0] + normals[i][j][0],
                       tab[i][j][1] + normals[i][j][1],
                       tab[i][j][2] + normals[i][j][2])
    glEnd()
    glEnable(GL_LIGHTING)


def startup(window):
    width, height = glfwGetFramebufferSize(window)
    update_viewport(window, width, height)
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

    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)

    for i in range(N):
        for j in range(N):
            u = i / (N - 1)
            v = j / (N - 1)
            r = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
            tab[i][j][0] = r * math.cos(math.pi * v)
            tab[i][j][1] = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
            tab[i][j][2] = r * math.sin(math.pi * v)
            normals[i][j] = normal(u, v)


def shutdown():
    pass


def light_source(light, theta, phi, color):
    x = R * math.cos(theta * math.pi / 180) * math.cos(phi * math.pi / 180)
    y = R * math.sin(phi * math.pi / 180)
    z = R * math.sin(theta * math.pi / 180) * math.cos(phi * math.pi / 180)

    glTranslatef(x, y, z)
    glDisable(GL_LIGHTING)
    glColor3f(color[0], color[1], color[2])
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glEnable(GL_LIGHTING)
    glTranslatef(-x, -y, -z)

    glLightfv(light, GL_POSITION, [x, y, z, 1.0])


def render(time):
    global theta
    global phi
    global theta1
    global phi1
    global delta_x
    global delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    if right_mouse_button_pressed:
        theta1 += delta_x * pix2angle
        phi1 += delta_y * pix2angle

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)

    light_source(GL_LIGHT0, theta, phi, light_diffuse)
    light_source(GL_LIGHT1, theta1, phi1, light1_diffuse)

    egg()

    if show_normals:
        draw_normals()

    delta_x = 0
    delta_y = 0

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


def change_component(step):
    lights = [light_ambient, light_diffuse, light_specular]
    light = lights[selected // 3]
    i = selected % 3
    light[i] = round(min(1.0, max(0.0, light[i] + step)), 1)
    print_light()


def print_light():
    names = ['ambient R', 'ambient G', 'ambient B',
             'diffuse R', 'diffuse G', 'diffuse B',
             'specular R', 'specular G', 'specular B']
    print('selected:', names[selected])
    print('ambient:', light_ambient[:3])
    print('diffuse:', light_diffuse[:3])
    print('specular:', light_specular[:3])


def keyboard_key_callback(window, key, scancode, action, mods):
    global selected
    global show_normals

    if key == GLFW_KEY_V and action == GLFW_PRESS:
        show_normals = not show_normals

    if key == GLFW_KEY_N and action == GLFW_PRESS:
        selected = (selected + 1) % 9
        print_light()

    if key == GLFW_KEY_UP and action == GLFW_PRESS:
        change_component(0.1)

    if key == GLFW_KEY_DOWN and action == GLFW_PRESS:
        change_component(-0.1)

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global mouse_x_pos_old
    global delta_y
    global mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed
    global right_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT and action == GLFW_PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0

    if button == GLFW_MOUSE_BUTTON_RIGHT and action == GLFW_PRESS:
        right_mouse_button_pressed = 1
    else:
        right_mouse_button_pressed = 0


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

    startup(window)
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()
