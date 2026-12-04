#!/usr/bin/env python3
import sys
import random

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

SEED = random.randint(0, 10000)
LEVEL = 3


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.5, 0.5, 0.5, 1.0)


def shutdown():
    pass


# zadanie 1
def draw_triangle():
    glBegin(GL_TRIANGLES)
    glColor3f(1.0, 0.0, 0.0)
    glVertex2f(-50.0, -50.0)
    glColor3f(0.0, 1.0, 0.0)
    glVertex2f(50.0, -50.0)
    glColor3f(0.0, 0.0, 1.0)
    glVertex2f(0.0, 50.0)
    glEnd()


# zadanie 2 i 3
def draw_rectangle(x, y, a, b, d=0.0):
    if d != 0.0:
        a = a * (1.0 + (random.random() - 0.5) * d)
        b = b * (1.0 + (random.random() - 0.5) * d)

    x1 = x - a / 2.0
    x2 = x + a / 2.0
    y1 = y - b / 2.0
    y2 = y + b / 2.0

    glColor3f(random.random(), random.random(), random.random())

    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)

    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()


# zadanie 4
def draw_carpet(x, y, a, b, level):
    if level == 0:
        draw_rectangle(x, y, a, b)
        return

    new_a = a / 3.0
    new_b = b / 3.0

    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i == 0 and j == 0:
                continue
            draw_carpet(x + i * new_a, y + j * new_b, new_a, new_b, level - 1)


# zadanie 5
def draw_sierpinski_triangle(x1, y1, x2, y2, x3, y3, level):
    if level == 0:
        glColor3f(random.random(), random.random(), random.random())
        glBegin(GL_TRIANGLES)
        glVertex2f(x1, y1)
        glVertex2f(x2, y2)
        glVertex2f(x3, y3)
        glEnd()
        return

    mx12, my12 = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    mx23, my23 = (x2 + x3) / 2.0, (y2 + y3) / 2.0
    mx31, my31 = (x3 + x1) / 2.0, (y3 + y1) / 2.0

    draw_sierpinski_triangle(x1, y1, mx12, my12, mx31, my31, level - 1)
    draw_sierpinski_triangle(mx12, my12, x2, y2, mx23, my23, level - 1)
    draw_sierpinski_triangle(mx31, my31, mx23, my23, x3, y3, level - 1)


def render(time):
    glClear(GL_COLOR_BUFFER_BIT)
    random.seed(SEED)

    # zadanie 1
    draw_triangle()

    # zadanie 2
    #draw_rectangle(0.0, 0.0, 100.0, 60.0)

    # zadanie 3
    #draw_rectangle(0.0, 0.0, 100.0, 60.0, 0.5)

    # zadanie 4
    #draw_carpet(0.0, 0.0, 160.0, 100.0, LEVEL)

    # zadanie 5
    draw_sierpinski_triangle(-80.0, -70.0, 80.0, -70.0, 0.0, 68.6, LEVEL)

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