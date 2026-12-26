#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *

eye = [0.0, 1.0, 10.0]
yaw = -90.0
pitch = 0.0
speed = 0.25

left_mouse_button_pressed = 0
first_mouse = True
mouse_x_pos_old = 0.0
mouse_y_pos_old = 0.0
delta_x = 0.0
delta_y = 0.0

keys_pressed = set()


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)


def shutdown():
    pass


def axes():
    glBegin(GL_LINES)
    glColor3f(1.0, 0.0, 0.0); glVertex3f(-5.0, 0.0, 0.0); glVertex3f(5.0, 0.0, 0.0)
    glColor3f(0.0, 1.0, 0.0); glVertex3f(0.0, -5.0, 0.0); glVertex3f(0.0, 5.0, 0.0)
    glColor3f(0.0, 0.0, 1.0); glVertex3f(0.0, 0.0, -5.0); glVertex3f(0.0, 0.0, 5.0)
    glEnd()


def example_object():
    glColor3f(1.0, 1.0, 1.0)
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    glRotatef(90, 1.0, 0.0, 0.0)
    glRotatef(-90, 0.0, 1.0, 0.0)

    gluSphere(quadric, 1.5, 10, 10)
    glTranslatef(0.0, 0.0, 1.1); gluCylinder(quadric, 1.0, 1.5, 1.5, 10, 5); glTranslatef(0.0, 0.0, -1.1)
    glTranslatef(0.0, 0.0, -2.6); gluCylinder(quadric, 0.0, 1.0, 1.5, 10, 5); glTranslatef(0.0, 0.0, 2.6)

    glRotatef(90, 1.0, 0.0, 1.0); glTranslatef(0.0, 0.0, 1.5); gluCylinder(quadric, 0.1, 0.0, 1.0, 5, 5)
    glTranslatef(0.0, 0.0, -1.5); glRotatef(-90, 1.0, 0.0, 1.0)

    glRotatef(-90, 1.0, 0.0, 1.0); glTranslatef(0.0, 0.0, 1.5); gluCylinder(quadric, 0.1, 0.0, 1.0, 5, 5)
    glTranslatef(0.0, 0.0, -1.5); glRotatef(90, 1.0, 0.0, 1.0)

    glRotatef(90, 0.0, 1.0, 0.0); glRotatef(-90, 1.0, 0.0, 0.0)
    gluDeleteQuadric(quadric)


def forward_vector():
    yaw_rad = yaw * math.pi / 180.0
    pitch_rad = pitch * math.pi / 180.0
    fx = math.cos(pitch_rad) * math.cos(yaw_rad)
    fy = math.sin(pitch_rad)
    fz = math.cos(pitch_rad) * math.sin(yaw_rad)
    length = math.sqrt(fx * fx + fy * fy + fz * fz) or 1.0
    return fx / length, fy / length, fz / length


def update_movement():
    fx, fy, fz = forward_vector()
    rx, rz = fz, -fx
    r_len = math.sqrt(rx * rx + rz * rz) or 1.0
    rx /= r_len
    rz /= r_len

    if GLFW_KEY_W in keys_pressed:
        eye[0] += fx * speed; eye[1] += fy * speed; eye[2] += fz * speed
    if GLFW_KEY_S in keys_pressed:
        eye[0] -= fx * speed; eye[1] -= fy * speed; eye[2] -= fz * speed
    if GLFW_KEY_A in keys_pressed:
        eye[0] += rx * speed; eye[2] += rz * speed
    if GLFW_KEY_D in keys_pressed:
        eye[0] -= rx * speed; eye[2] -= rz * speed


def render(time):
    global yaw, pitch, delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    update_movement()

    if left_mouse_button_pressed:
        yaw = (yaw + delta_x * 0.25) % 360.0
        pitch = max(-89.0, min(89.0, pitch - delta_y * 0.25))

    fx, fy, fz = forward_vector()
    gluLookAt(eye[0], eye[1], eye[2],
              eye[0] + fx, eye[1] + fy, eye[2] + fz,
              0.0, 1.0, 0.0)

    axes()
    example_object()

    delta_x = 0.0
    delta_y = 0.0
    glFlush()


def update_viewport(window, width, height):
    if height == 0:
        height = 1
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(70, 1.0, 0.1, 300.0)

    if width <= height:
        glViewport(0, int((height - width) / 2), width, width)
    else:
        glViewport(int((width - height) / 2), 0, height, height)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def keyboard_key_callback(window, key, scancode, action, mods):
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif action == GLFW_PRESS:
        keys_pressed.add(key)
    elif action == GLFW_RELEASE:
        keys_pressed.discard(key)


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y, mouse_x_pos_old, mouse_y_pos_old, first_mouse

    if first_mouse:
        mouse_x_pos_old = x_pos
        mouse_y_pos_old = y_pos
        first_mouse = False
        return

    delta_x += x_pos - mouse_x_pos_old
    delta_y += y_pos - mouse_y_pos_old
    mouse_x_pos_old = x_pos
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed
    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == GLFW_PRESS else 0


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(400, 400, "Zad 5 - kamera FPS (WASD + LPM)", None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
    glfwSetCursorPosCallback(window, mouse_motion_callback)
    glfwSetMouseButtonCallback(window, mouse_button_callback)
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