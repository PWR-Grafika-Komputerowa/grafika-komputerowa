#!/usr/bin/env python3
import sys
import math
import random

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

colors = []


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.5, 0.5, 0.5, 1.0)
    random.seed()
    for _ in range(4):
        colors.append((random.random(), random.random(), random.random()))


def shutdown():
    pass


def draw_rectangle(x, y, a, b, d=0.0):
    hx = a * (1.0 + d) / 2
    hy = b * (1.0 + d) / 2

    bl = (x - hx, y - hy)
    tl = (x - hx, y + hy)
    tr = (x + hx, y + hy)
    br = (x + hx, y - hy)

    glBegin(GL_TRIANGLES)
    glColor3fv(colors[0])
    glVertex2fv(bl)
    glColor3fv(colors[1])
    glVertex2fv(tl)
    glColor3fv(colors[2])
    glVertex2fv(tr)

    glColor3fv(colors[0])
    glVertex2fv(bl)
    glColor3fv(colors[2])
    glVertex2fv(tr)
    glColor3fv(colors[3])
    glVertex2fv(br)
    glEnd()


def render(time):
    glClear(GL_COLOR_BUFFER_BIT)

    d = 0.4 * math.sin(time)
    draw_rectangle(0.0, 0.0, 100.0, 60.0, d)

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
        glOrtho(-100.0, 100.0, -100.0 / aspect_ratio, 100.0 / aspect_ratio,
                1.0, -1.0)
    else:
        glOrtho(-100.0 * aspect_ratio, 100.0 * aspect_ratio, -100.0, 100.0,
                1.0, -1.0)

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
