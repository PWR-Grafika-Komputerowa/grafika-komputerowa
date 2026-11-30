#!/usr/bin/env python3
import math
import sys

import numpy

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


N = 31
R = 1.25  # promien od srodka
r = 0.22  # promien rurki
LINK_COUNT = 5
ARC_RADIUS = 6.5
ANGLE_STEP = 15.0
pivot = (0.0, 0.0, 0.0)
array = numpy.zeros((N, N, 3))
colors = numpy.zeros((N, N, 3))
def generate_vertices():
    u = numpy.linspace(0.0, 1.0, N)
    v = numpy.linspace(0.0, 1.0, N)
    # wzory parametryczne torusa
    for i in range(N):
        angle_u = 2 * math.pi * u[i]
        for j in range(N):
            angle_v = 2 * math.pi * v[j]
            radius = R + r * math.cos(angle_v)
            array[i, j, 0] = radius * math.cos(angle_u)
            array[i, j, 1] = radius * math.sin(angle_u)
            array[i, j, 2] = r * math.sin(angle_v)
    array[-1, :] = array[0, :]
    array[:, -1] = array[:, 0]


def generate_colors():
    colors[:, :, :] = numpy.random.random((N, N, 3))
    colors[-1, :] = colors[0, :]
    colors[:, -1] = colors[:, 0]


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


def draw_torus():
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            draw_vertex(i, j)
            draw_vertex(i + 1, j)
        glEnd()

def draw_chain():
    for i in range(LINK_COUNT):
        angle = (i - (LINK_COUNT - 1) / 2) * ANGLE_STEP
        angle_rad = math.radians(angle)
        x = ARC_RADIUS * math.sin(angle_rad)
        y = ARC_RADIUS * (1 - math.cos(angle_rad))
        glPushMatrix()
        glTranslatef(x, y, 0.0)
        glRotatef(angle, 0.0, 0.0, 1.0)
        glRotatef(90.0 * (i % 2), 1.0, 0.0, 0.0)
        draw_torus()
        glPopMatrix()


def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    axes()
    glTranslatef(pivot[0], pivot[1], pivot[2])
    spin(time * 180 / 3.1415)
    glTranslatef(-pivot[0], -pivot[1], -pivot[2])
    draw_chain()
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
