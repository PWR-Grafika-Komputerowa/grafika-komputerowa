#!/usr/bin/env python3
import sys
import math
import random

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

N = 21
tab = [[[0.0] * 3 for i in range(N)] for j in range(N)]
colors = [[[0.0] * 3 for i in range(N)] for j in range(N)]


def init_egg():
    u_vals = [i / (N - 1) for i in range(N)]
    v_vals = [j / (N - 1) for j in range(N)]

    for i in range(N):
        for j in range(N):
            u = u_vals[i]
            v = v_vals[j]
            p = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
            tab[i][j][0] = p * math.cos(math.pi * v)
            tab[i][j][1] = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
            tab[i][j][2] = p * math.sin(math.pi * v)
            colors[i][j] = [random.random(), random.random(), random.random()]

    for j in range(N):
        colors[0][j] = colors[0][0]
        colors[N - 1][j] = colors[0][0]
        if N % 2 == 1:
            colors[N // 2][j] = colors[N // 2][0]

    for i in range(N):
        colors[i][N - 1] = colors[N - 1 - i][0]


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    init_egg()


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


def spin(angle):
    glRotatef(angle, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)
    glRotatef(angle, 0.0, 0.0, 1.0)


# zadanie 1
def draw_egg_points():
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_POINTS)
    for i in range(N):
        for j in range(N):
            glVertex3fv(tab[i][j])
    glEnd()


# zadanie 2
def draw_egg_lines():
    glColor3f(1.0, 1.0, 1.0)
    glBegin(GL_LINES)
    for i in range(N - 1):
        for j in range(N - 1):
            glVertex3fv(tab[i][j])
            glVertex3fv(tab[i + 1][j])

            glVertex3fv(tab[i][j])
            glVertex3fv(tab[i][j + 1])
    glEnd()


# zadanie 3
def draw_egg_triangles():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            glColor3fv(colors[i][j])
            glVertex3fv(tab[i][j])
            glColor3fv(colors[i + 1][j])
            glVertex3fv(tab[i + 1][j])
            glColor3fv(colors[i][j + 1])
            glVertex3fv(tab[i][j + 1])

            glColor3fv(colors[i + 1][j])
            glVertex3fv(tab[i + 1][j])
            glColor3fv(colors[i + 1][j + 1])
            glVertex3fv(tab[i + 1][j + 1])
            glColor3fv(colors[i][j + 1])
            glVertex3fv(tab[i][j + 1])
    glEnd()


# zadanie 4
def draw_egg_strip():
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            glColor3fv(colors[i][j])
            glVertex3fv(tab[i][j])
            glColor3fv(colors[i + 1][j])
            glVertex3fv(tab[i + 1][j])
        glEnd()


# zadanie 5
def draw_pyramid(x, y, z, a, h, level):
    if level == 0:
        a2 = a / 2.0
        top = [x, y + h, z]
        p1 = [x - a2, y, z - a2]
        p2 = [x + a2, y, z - a2]
        p3 = [x + a2, y, z + a2]
        p4 = [x - a2, y, z + a2]

        c_top = [1.0, 1.0, 0.0]
        c1 = [1.0, 0.0, 0.0]
        c2 = [0.0, 1.0, 0.0]
        c3 = [0.0, 0.0, 1.0]
        c4 = [1.0, 0.0, 1.0]

        glBegin(GL_TRIANGLES)
        glColor3fv(c_top)
        glVertex3fv(top)
        glColor3fv(c1)
        glVertex3fv(p1)
        glColor3fv(c2)
        glVertex3fv(p2)

        glColor3fv(c_top)
        glVertex3fv(top)
        glColor3fv(c2)
        glVertex3fv(p2)
        glColor3fv(c3)
        glVertex3fv(p3)

        glColor3fv(c_top)
        glVertex3fv(top)
        glColor3fv(c3)
        glVertex3fv(p3)
        glColor3fv(c4)
        glVertex3fv(p4)

        glColor3fv(c_top)
        glVertex3fv(top)
        glColor3fv(c4)
        glVertex3fv(p4)
        glColor3fv(c1)
        glVertex3fv(p1)

        glColor3fv(c1)
        glVertex3fv(p1)
        glColor3fv(c2)
        glVertex3fv(p2)
        glColor3fv(c3)
        glVertex3fv(p3)

        glColor3fv(c1)
        glVertex3fv(p1)
        glColor3fv(c3)
        glVertex3fv(p3)
        glColor3fv(c4)
        glVertex3fv(p4)
        glEnd()
        return

    a2 = a / 2.0
    a4 = a / 4.0
    h2 = h / 2.0

    draw_pyramid(x - a4, y, z - a4, a2, h2, level - 1)
    draw_pyramid(x + a4, y, z - a4, a2, h2, level - 1)
    draw_pyramid(x + a4, y, z + a4, a2, h2, level - 1)
    draw_pyramid(x - a4, y, z + a4, a2, h2, level - 1)
    draw_pyramid(x, y + h2, z, a2, h2, level - 1)


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    spin(time * 180 / 3.1415)
    axes()

    # zadanie 1
    draw_egg_points()

    # zadanie 2
    #draw_egg_lines()

    # zadanie 3
    #draw_egg_triangles()

    # zadanie 4
    #draw_egg_strip()

    # zadanie 5
    #draw_pyramid(0.0, -3.0, 0.0, 6.0, 6.0, 3)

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


def main():
    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, __file__, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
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