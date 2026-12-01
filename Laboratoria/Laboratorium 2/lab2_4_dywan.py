#!/usr/bin/env python3
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

DEPTH = 4


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.5, 0.5, 0.5, 1.0)


def shutdown():
    pass


def draw_rectangle(x, y, a, b):
    hx = a / 2
    hy = b / 2

    glBegin(GL_TRIANGLES)
    glVertex2f(x - hx, y - hy)
    glVertex2f(x - hx, y + hy)
    glVertex2f(x + hx, y + hy)

    glVertex2f(x - hx, y - hy)
    glVertex2f(x + hx, y + hy)
    glVertex2f(x + hx, y - hy)
    glEnd()


def carpet(x, y, a, level):
    if level == 0:
        draw_rectangle(x, y, a, a)
        return

    s = a / 3
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            carpet(x + dx * s, y + dy * s, s, level - 1)


def render(time):
    glClear(GL_COLOR_BUFFER_BIT)

    glColor3f(0.9, 0.9, 0.2)
    carpet(0.0, 0.0, 180.0, DEPTH)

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
