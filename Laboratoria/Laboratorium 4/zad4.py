#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *

camera_mode = True  # True: kamera orbitalna, False: obrót i skalowanie obiektu

theta = 0.0
phi = 0.0
scale = 1.0
R = 10.0

R_MIN = 3.0
R_MAX = 25.0
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
first_mouse = True
mouse_x_pos_old = 0.0
mouse_y_pos_old = 0.0
delta_x = 0.0
delta_y = 0.0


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


def render(time):
    global theta, phi, scale, R, delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    if camera_mode:
        if left_mouse_button_pressed:
            theta = (theta + delta_x * pix2angle) % 360.0
            phi = (phi + delta_y * pix2angle) % 360.0
        if right_mouse_button_pressed:
            R = max(R_MIN, min(R_MAX, R + delta_y * 0.05))

        theta_rad = math.fmod(theta * math.pi / 180.0, 2.0 * math.pi)
        phi_rad = math.fmod(phi * math.pi / 180.0, 2.0 * math.pi)

        x_eye = R * math.cos(phi_rad) * math.cos(theta_rad)
        y_eye = R * math.sin(phi_rad)
        z_eye = R * math.cos(phi_rad) * math.sin(theta_rad)

        # Odwrócenie wektora up przy przejściu "do góry nogami" nad/pod obiektem
        up_y = -1.0 if math.cos(phi_rad) < 0.0 else 1.0

        gluLookAt(x_eye, y_eye, z_eye,
                  0.0, 0.0, 0.0, 0.0, up_y, 0.0)
    else:
        if left_mouse_button_pressed:
            theta = (theta + delta_x * pix2angle) % 360.0
            phi = (phi + delta_y * pix2angle) % 360.0
        if right_mouse_button_pressed:
            scale = max(0.2, min(4.0, scale + delta_y * 0.01))

        gluLookAt(0.0, 0.0, R,
                  0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
        glScalef(scale, scale, scale)
        glRotatef(theta, 0.0, 1.0, 0.0)
        glRotatef(phi, 1.0, 0.0, 0.0)

    axes()
    example_object()

    delta_x = 0.0
    delta_y = 0.0
    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    if height == 0:
        height = 1
    pix2angle = 360.0 / max(width, 1)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(70, 1.0, 0.1, 300.0)

    if width <= height:
        glViewport(0, int((height - width) / 2), width, width)
    else:
        glViewport(int((width - height) / 2), 0, height, height)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def update_title(window):
    mode_name = "KAMERA ORBITALNA" if camera_mode else "OBROT OBIEKTU"
    glfwSetWindowTitle(window, f"Zad 4 - {mode_name} (M: zmiana)")


def keyboard_key_callback(window, key, scancode, action, mods):
    global camera_mode
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_M and action == GLFW_PRESS:
        camera_mode = not camera_mode
        update_title(window)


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
    global left_mouse_button_pressed, right_mouse_button_pressed
    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == GLFW_PRESS else 0
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = 1 if action == GLFW_PRESS else 0


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(400, 400, "Zad 4", None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)

    glfwMakeContextCurrent(window)
    update_title(window)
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