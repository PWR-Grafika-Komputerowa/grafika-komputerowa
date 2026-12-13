import sys
import math
import random
import numpy as np

from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *

ZADANIE = "5_0"

N = 30

tab_egg = np.zeros((N, N, 3))
tab_torus = np.zeros((N, N, 3))
colors = np.zeros((N, N, 3))

current_model = 1


def key_callback(window, key, scancode, action, mods):
    global current_model
    if action == GLFW_PRESS:
        if key == GLFW_KEY_ESCAPE:
            glfwSetWindowShouldClose(window, GLFW_TRUE)
        elif key == GLFW_KEY_1:
            current_model = 1
        elif key == GLFW_KEY_2:
            current_model = 2


def spin(angle):
    glRotatef(angle, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)
    glRotatef(angle, 0.0, 0.0, 1.0)


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    R = 4.0
    r = 1.5

    for i in range(N):
        u = i / (N - 1)
        for j in range(N):
            v = j / (N - 1)

            a = -90 * u ** 5 + 225 * u ** 4 - 270 * u ** 3 + 180 * u ** 2 - 45 * u
            tab_egg[i][j][0] = a * math.cos(math.pi * v)
            tab_egg[i][j][1] = 160 * u ** 4 - 320 * u ** 3 + 160 * u ** 2 - 5
            tab_egg[i][j][2] = a * math.sin(math.pi * v)

            tab_torus[i][j][0] = (R + r * math.cos(2 * math.pi * v)) * math.cos(2 * math.pi * u)
            tab_torus[i][j][1] = (R + r * math.cos(2 * math.pi * v)) * math.sin(2 * math.pi * u)
            tab_torus[i][j][2] = r * math.sin(2 * math.pi * v)

            colors[i][j] = [random.random(), random.random(), random.random()]

    for i in range(N):
        colors[i][N - 1] = colors[i][0]
    for j in range(N):
        colors[N - 1][j] = colors[0][j]


def shutdown():
    pass


def axes():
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


def begin_frame(time, rotate):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    axes()
    if rotate:
        spin(time * 180 / math.pi)


def render_3_0(time):
    begin_frame(time, False)
    glPointSize(3.0)
    glBegin(GL_POINTS)
    glColor3f(1.0, 1.0, 0.0)
    for i in range(N):
        for j in range(N):
            glVertex3fv(tab_egg[i][j])
    glEnd()
    glFlush()


def render_3_5(time):
    begin_frame(time, True)
    glColor3f(1.0, 1.0, 0.0)
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            if i < N - 1:
                glVertex3fv(tab_egg[i][j])
                glVertex3fv(tab_egg[i + 1][j])
            if j < N - 1:
                glVertex3fv(tab_egg[i][j])
                glVertex3fv(tab_egg[i][j + 1])
    glEnd()
    glFlush()


def render_4_0(time):
    begin_frame(time, True)
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            for (a, b) in ((i, j), (i + 1, j), (i, j + 1)):
                glColor3fv(colors[a][b])
                glVertex3fv(tab_egg[a][b])
            for (a, b) in ((i + 1, j), (i + 1, j + 1), (i, j + 1)):
                glColor3fv(colors[a][b])
                glVertex3fv(tab_egg[a][b])
    glEnd()
    glFlush()


def draw_strip(tab):
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            glColor3fv(colors[i][j])
            glVertex3fv(tab[i][j])
            glColor3fv(colors[i + 1][j])
            glVertex3fv(tab[i + 1][j])
        glEnd()


def render_4_5(time):
    begin_frame(time, True)
    draw_strip(tab_egg)
    glFlush()


def render_5_0(time):
    begin_frame(time, True)
    if current_model == 1:
        draw_strip(tab_egg)
    else:
        draw_strip(tab_torus)
    glFlush()


def update_viewport(window, width, height):
    if width == 0:
        width = 1
    if height == 0:
        height = 1
    aspect_ratio = width / height

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()

    if width <= height:
        glOrtho(-7.5, 7.5, -7.5 / aspect_ratio, 7.5 / aspect_ratio, 7.5, -7.5)
    else:
        glOrtho(-7.5 * aspect_ratio, 7.5 * aspect_ratio, -7.5, 7.5, 7.5, -7.5)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


LISTA_zadan = {
    "3_0": render_3_0,
    "3_5": render_3_5,
    "4_0": render_4_0,
    "4_5": render_4_5,
    "5_0": render_5_0,
}


def main():
    render_fn = LISTA_zadan[ZADANIE]

    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, "Lab 3 - " + ZADANIE, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, key_callback)
    glfwSwapInterval(1)

    startup()
    while not glfwWindowShouldClose(window):
        render_fn(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()
