#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

R_MIN = 3.0
R_MAX = 25.0

camera_mode = True

# Stan trybu kamery
cam_theta = 90.0
cam_phi = 0.0
R = 10.0

# Stan trybu obrotu obiektu
obj_theta = 0.0
obj_phi = 0.0
scale = 1.0

pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = None
mouse_y_pos_old = None
delta_x = 0
delta_y = 0


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)
    print("Sterowanie (Zadanie 4.5):")
    print("  C                - przełącz tryb: kamera / obiekt (aktualnie: kamera)")
    print("  LPM + ruch myszą - obrót kamery lub obiektu")
    print("  PPM + ruch myszą - przybliżanie/oddalanie kamery [3.0..25.0] lub skalowanie obiektu")
    print("  ESC              - wyjście")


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


def example_object():
    glColor3f(1.0, 1.0, 1.0)

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    glRotatef(90, 1.0, 0.0, 0.0)
    glRotatef(-90, 0.0, 1.0, 0.0)

    gluSphere(quadric, 1.5, 10, 10)

    glTranslatef(0.0, 0.0, 1.1)
    gluCylinder(quadric, 1.0, 1.5, 1.5, 10, 5)
    glTranslatef(0.0, 0.0, -1.1)

    glTranslatef(0.0, 0.0, -2.6)
    gluCylinder(quadric, 0.0, 1.0, 1.5, 10, 5)
    glTranslatef(0.0, 0.0, 2.6)

    glRotatef(90, 1.0, 0.0, 1.0)
    glTranslatef(0.0, 0.0, 1.5)
    gluCylinder(quadric, 0.1, 0.0, 1.0, 5, 5)
    glTranslatef(0.0, 0.0, -1.5)
    glRotatef(-90, 1.0, 0.0, 1.0)

    glRotatef(-90, 1.0, 0.0, 1.0)
    glTranslatef(0.0, 0.0, 1.5)
    gluCylinder(quadric, 0.1, 0.0, 1.0, 5, 5)
    glTranslatef(0.0, 0.0, -1.5)
    glRotatef(90, 1.0, 0.0, 1.0)

    glRotatef(90, 0.0, 1.0, 0.0)
    glRotatef(-90, 1.0, 0.0, 0.0)
    gluDeleteQuadric(quadric)


def render(time):
    global cam_theta, cam_phi, R
    global obj_theta, obj_phi, scale
    global delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    if camera_mode:
        cam_theta = cam_theta % 360.0
        cam_phi = cam_phi % 360.0
        up_y = -1.0 if 90.0 < cam_phi < 270.0 else 1.0

        if left_mouse_button_pressed:
            cam_theta = (cam_theta + delta_x * pix2angle * up_y) % 360.0
            cam_phi = (cam_phi + delta_y * pix2angle) % 360.0
            up_y = -1.0 if 90.0 < cam_phi < 270.0 else 1.0

        if right_mouse_button_pressed:
            R = max(R_MIN, min(R_MAX, R + delta_y * 0.05))

        delta_x = 0
        delta_y = 0

        theta_rad = math.radians(cam_theta)
        phi_rad = math.radians(cam_phi)

        x_eye = R * math.cos(theta_rad) * math.cos(phi_rad)
        y_eye = R * math.sin(phi_rad)
        z_eye = R * math.sin(theta_rad) * math.cos(phi_rad)

        # Wektor styczny do południka zapobiega osobliwości na biegunach (phi = 90 lub 270)
        if abs(math.cos(phi_rad)) < 1e-4:
            up_x = -math.cos(theta_rad) * math.sin(phi_rad)
            up_y_vec = math.cos(phi_rad)
            up_z = -math.sin(theta_rad) * math.sin(phi_rad)
        else:
            up_x, up_y_vec, up_z = 0.0, up_y, 0.0

        gluLookAt(x_eye, y_eye, z_eye,
                  0.0, 0.0, 0.0, up_x, up_y_vec, up_z)
    else:
        if left_mouse_button_pressed:
            obj_theta += delta_x * pix2angle
            obj_phi += delta_y * pix2angle

        if right_mouse_button_pressed:
            scale = max(0.1, min(5.0, scale + (delta_x - delta_y) * 0.005))

        delta_x = 0
        delta_y = 0

        gluLookAt(viewer[0], viewer[1], viewer[2],
                  0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

        glRotatef(obj_theta, 0.0, 1.0, 0.0)
        glRotatef(obj_phi, 1.0, 0.0, 0.0)
        glScalef(scale, scale, scale)

    axes()
    example_object()

    glFlush()


def update_viewport(window, width, height):
    global pix2angle

    if width == 0:
        width = 1
    if height == 0:
        height = 1

    pix2angle = 360.0 / width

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
    global camera_mode

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_C and action == GLFW_PRESS:
        camera_mode = not camera_mode
        mode_label = "kamera" if camera_mode else "obiekt"
        print(f"Aktywny tryb: {mode_label}")


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old

    if mouse_x_pos_old is None or mouse_y_pos_old is None:
        mouse_x_pos_old = x_pos
        mouse_y_pos_old = y_pos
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

    window = glfwCreateWindow(400, 400, __file__, None, None)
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
