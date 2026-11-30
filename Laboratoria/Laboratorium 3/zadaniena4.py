#!/usr/bin/env python3
import math
import sys

import numpy

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


N = 31
pivot = (0.0, 0.0, 0.0)
array = numpy.zeros((N, N, 3))
colors = numpy.zeros((N, N, 3))
def generate_vertices():
    u = numpy.linspace(0.0, 1.0, N)
    v = numpy.linspace(0.0, 1.0, N)
    for i in range(N):
        ui = u[i]
        radius = -90 * ui**5 + 225 * ui**4 - 270 * ui**3 + 180 * ui**2 - 45 * ui
        y = 160 * ui**4 - 320 * ui**3 + 160 * ui**2 - 5
        for j in range(N):
            array[i, j, 0] = radius * math.cos(math.pi * v[j])
            array[i, j, 1] = y
            array[i, j, 2] = radius * math.sin(math.pi * v[j])
    array[:, -1] = array[::-1, 0]


def generate_colors():
    colors[:, :, :] = numpy.random.random((N, N, 3))
    colors[:, -1] = colors[::-1, 0]
    colors[0, :] = colors[0, 0]
    colors[-1, :] = colors[0, 0]
    colors[N // 2, :] = colors[N // 2, 0]


def draw_vertex(i, j):
    glColor3fv(colors[i, j])
    glVertex3fv(array[i, j])


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    generate_vertices()
    generate_colors()
    glShadeModel(GL_SMOOTH)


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


def generate_egg_with_triangles():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            draw_vertex(i, j)
            draw_vertex(i + 1, j)
            draw_vertex(i, j + 1)

            draw_vertex(i, j + 1)
            draw_vertex(i + 1, j)
            draw_vertex(i + 1, j + 1)
    glEnd()


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    axes()

    glTranslatef(pivot[0], pivot[1], pivot[2])
    spin(time * 180 / 3.14)
    glTranslatef(-pivot[0], -pivot[1], -pivot[2])
    generate_egg_with_triangles()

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
