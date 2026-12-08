#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Zadanie 3.5: Trójkąt Sierpińskiego 
LEVELS = 3
SIZE = 7.0


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)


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


def draw_pyramid(x, y, z, size):
    half = size / 2.0
    h = size * math.sqrt(2.0) / 2.0

    # Wierzchołki podstawy i wierzchołek górny
    p0 = [x - half, y, z - half]
    p1 = [x + half, y, z - half]
    p2 = [x + half, y, z + half]
    p3 = [x - half, y, z + half]
    top = [x, y + h, z]

    # Kolory wierzchołków 
    c0 = [1.0, 0.0, 0.0]
    c1 = [0.0, 1.0, 0.0]
    c2 = [0.0, 0.0, 1.0]
    c3 = [1.0, 0.0, 1.0]
    c_top = [1.0, 1.0, 0.0]

    faces = [
        # 4 ściany boczne
        (p0, c0, p1, c1, top, c_top),
        (p1, c1, p2, c2, top, c_top),
        (p2, c2, p3, c3, top, c_top),
        (p3, c3, p0, c0, top, c_top),
        # Podstawa 
        (p0, c0, p1, c1, p2, c2),
        (p0, c0, p2, c2, p3, c3),
    ]

    glBegin(GL_TRIANGLES)
    for v1, col1, v2, col2, v3, col3 in faces:
        glColor3fv(col1)
        glVertex3fv(v1)
        glColor3fv(col2)
        glVertex3fv(v2)
        glColor3fv(col3)
        glVertex3fv(v3)
    glEnd()


def draw_sierpinski(x, y, z, size, level):
    if level == 0:
        draw_pyramid(x, y, z, size)
        return

    half = size / 2.0
    q = size / 4.0
    h_half = half * math.sqrt(2.0) / 2.0

    # 4 dolne ostrosłupy w narożnikach podstawy + 1 górny
    draw_sierpinski(x - q, y, z - q, half, level - 1)
    draw_sierpinski(x + q, y, z - q, half, level - 1)
    draw_sierpinski(x + q, y, z + q, half, level - 1)
    draw_sierpinski(x - q, y, z + q, half, level - 1)
    draw_sierpinski(x, y + h_half, z, half, level - 1)


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    spin(time * 180 / math.pi)

    axes()
    h = SIZE * math.sqrt(2.0) / 2.0
    draw_sierpinski(0.0, -h / 2.0, 0.0, SIZE, LEVELS)

    glFlush()


def update_viewport(window, width, height):
    if height == 0:
        height = 1
    if width == 0:
        width = 1
    aspectRatio = width / height

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()

    if width <= height:
        glOrtho(-7.5, 7.5, -7.5 / aspectRatio, 7.5 / aspectRatio, 7.5, -7.5)
    else:
        glOrtho(-7.5 * aspectRatio, 7.5 * aspectRatio, -7.5, 7.5, 7.5, -7.5)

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
