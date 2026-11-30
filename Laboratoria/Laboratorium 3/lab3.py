#!/usr/bin/env python3
import math
import random
import sys

from glfw.GLFW import *
from OpenGL.GL import *

N = 30
tab = [[[0.0] * 3 for i in range(N)] for j in range(N)]
colors = [[[0.0] * 3 for i in range(N)] for j in range(N)]

def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    calculate_egg()
    calculate_colors()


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

def calculate_egg():
    u = [i / (N - 1) for i in range(N)]
    v = [j / (N - 1) for j in range(N)]

    for i in range(N):
        for j in range(N):
            tab[i][j][0] = (-90 * u[i] ** 5 + 225 * u[i] ** 4 - 270 * u[i] ** 3 + 180 * u[i] ** 2 - 45 * u[i]) * math.cos(math.pi * v[j])
            tab[i][j][1] = 160 * u[i] ** 4 - 320 * u[i] ** 3 + 160 * u[i] ** 2 - 5
            tab[i][j][2] = (-90 * u[i] ** 5 + 225 * u[i] ** 4 - 270 * u[i] ** 3 + 180 * u[i] ** 2 - 45 * u[ i]) * math.sin(math.pi * v[j])

def calculate_colors():
    for i in range(N):
        for j in range(N):
            colors[i][j][0] = random.random()
            colors[i][j][1] = random.random()
            colors[i][j][2] = random.random()


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    spin(time * 180 /3.1415)

    #render_egg_points(N)
    #render_egg_lines(N)
    #render_egg_triangles(N)
    render_egg_triangle_strip(N)

    axes()

    glFlush()

# Funkcja do zadania 1 (rysowanie punktów)
def render_egg_points(N):
    glBegin(GL_POINTS)
    for i in range(N):
        for j in range(N):
            glVertex(tab[i][j])
    glEnd()

# Funkcja do zadania 2 (rysowanie lini)
def render_egg_lines(N):
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            if i + 1 < N:
                glVertex(tab[i][j])
                glVertex(tab[i + 1][j])

            if j + 1 < N:
                glVertex(tab[i][j])
                glVertex(tab[i][j + 1])
    glEnd()

# Funkcja do zadania 3 (rysowanie trójkątów)
def render_egg_triangles(N):
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            glColor(colors[i][j])
            glVertex(tab[i][j])

            glColor(colors[i + 1][j])
            glVertex(tab[i + 1][j])

            glColor(colors[i][j + 1])
            glVertex(tab[i][j + 1])

            glColor(colors[i + 1][j])
            glVertex(tab[i + 1][j])

            glColor(colors[i + 1][j + 1])
            glVertex(tab[i + 1][j + 1])

            glColor(colors[i][j + 1])
            glVertex(tab[i][j + 1])
    glEnd()

# Funkcja do zadania 4 (rysowanie pasów trójkątów)
def render_egg_triangle_strip(N):
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            glColor(colors[i][j])
            glVertex(tab[i][j])

            glColor(colors[i + 1][j])
            glVertex(tab[i + 1][j])
        glEnd()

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

def spin(angle):
    glRotate(angle, 1.0, 0.0, 0.0)
    glRotate(angle, 0.0, 1.0, 0.0)
    glRotate(angle, 0.0, 0.0, 1.0)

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
