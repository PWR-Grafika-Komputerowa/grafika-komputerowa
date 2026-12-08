#!/usr/bin/env python3
import sys
from math import sin, cos, radians, sqrt, pi

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

MODE_OBJECT = 1
MODE_ORBIT = 2
MODE_FPS = 3
mode = MODE_OBJECT

window_handle = None

viewer = [0.0, 0.0, 10.0]

theta = 0.0
phi = 0.0
scale = 1.0
SCALE_MIN, SCALE_MAX = 0.2, 3.0

R = 10.0
R_MIN, R_MAX = 4.0, 40.0

fps_pos = [0.0, 1.0, 10.0]
fps_yaw = -90.0
fps_pitch = 0.0
FPS_SPEED = 6.0
FPS_SENSITIVITY = 0.1
keys_down = set()

pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0
first_mouse = True

last_time = 0.0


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


def clamp(value, low, high):
    return max(low, min(high, value))


def update_mode_title():
    names = {
        MODE_OBJECT: "[1] obrot obiektu (LPM - obrot, PPM - skala)",
        MODE_ORBIT: "[2] kamera wokol obiektu (LPM - obrot, PPM - zoom)",
        MODE_FPS: "[3] kamera FPS (WSAD - ruch, spacja/Shift - gora/dol, mysz - obrot)",
    }
    if window_handle:
        glfwSetWindowTitle(window_handle, "lab4 - " + names[mode])


MODE_HELP = {
    MODE_OBJECT: "Tryb 1 - obrot obiektu: LPM + mysz obraca obiekt, PPM + mysz w pionie skaluje.",
    MODE_ORBIT: "Tryb 2 - kamera wokol obiektu LPM + mysz obraca kamere wokol obiektu, PPM + mysz w pionie zmienia odleglosc kamery od obiektu.",
    MODE_FPS: "Tryb 3 - kamera FPS: WSAD - ruch, spacja/Shift - gora/dol, mysz - obrot.",
}


def print_help():
    print("Sterowanie: 1 / 2 / 3 - zmiana trybu, ESC - wyjscie")
    for text in MODE_HELP.values():
        print("  " + text)


def set_mode(new_mode):
    global mode, first_mouse, delta_x, delta_y
    mode = new_mode
    first_mouse = True
    delta_x = 0
    delta_y = 0
    if window_handle:
        glfwSetInputMode(window_handle, GLFW_CURSOR,
                         GLFW_CURSOR_DISABLED if mode == MODE_FPS
                         else GLFW_CURSOR_NORMAL)
    update_mode_title()
    print(MODE_HELP[mode])


def update_fps_camera(dt):
    yaw = radians(fps_yaw)
    pitch = radians(fps_pitch)

    fx = cos(pitch) * cos(yaw)
    fy = sin(pitch)
    fz = cos(pitch) * sin(yaw)

    rx, rz = -fz, fx
    length = sqrt(rx * rx + rz * rz) or 1.0
    rx, rz = rx / length, rz / length

    step = FPS_SPEED * dt
    if GLFW_KEY_W in keys_down:
        fps_pos[0] += fx * step
        fps_pos[1] += fy * step
        fps_pos[2] += fz * step
    if GLFW_KEY_S in keys_down:
        fps_pos[0] -= fx * step
        fps_pos[1] -= fy * step
        fps_pos[2] -= fz * step
    if GLFW_KEY_D in keys_down:
        fps_pos[0] += rx * step
        fps_pos[2] += rz * step
    if GLFW_KEY_A in keys_down:
        fps_pos[0] -= rx * step
        fps_pos[2] -= rz * step
    if GLFW_KEY_SPACE in keys_down:
        fps_pos[1] += step
    if GLFW_KEY_LEFT_SHIFT in keys_down:
        fps_pos[1] -= step

    return fx, fy, fz


def render(time):
    global theta, phi, scale
    global R
    global fps_yaw, fps_pitch
    global delta_x, delta_y, last_time

    dt = time - last_time
    last_time = time

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    if mode == MODE_OBJECT:
        gluLookAt(viewer[0], viewer[1], viewer[2],
                  0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

        if left_mouse_button_pressed:
            theta += delta_x * pix2angle
            phi += delta_y * pix2angle
        if right_mouse_button_pressed:
            scale = clamp(scale + delta_y * 0.01, SCALE_MIN, SCALE_MAX)

        glRotatef(theta, 0.0, 1.0, 0.0)
        glRotatef(phi, 1.0, 0.0, 0.0)
        glScalef(scale, scale, scale)

    elif mode == MODE_ORBIT:
        if left_mouse_button_pressed:
            theta += delta_x * pix2angle
            phi += delta_y * pix2angle
        if right_mouse_button_pressed:
            R = clamp(R + delta_y * 0.05, R_MIN, R_MAX)

        theta %= 360.0
        phi %= 360.0

        x_eye = R * cos(theta * pi / 180.0) * cos(phi * pi / 180.0)
        y_eye = R * sin(phi * pi / 180.0)
        z_eye = R * sin(theta * pi / 180.0) * cos(phi * pi / 180.0)

        up_y = -1.0 if 90.0 < phi < 270.0 else 1.0

        gluLookAt(x_eye, y_eye, z_eye,
                  0.0, 0.0, 0.0, 0.0, up_y, 0.0)

    else:
        fps_yaw = (fps_yaw + delta_x * FPS_SENSITIVITY) % 360.0
        fps_pitch = clamp(fps_pitch - delta_y * FPS_SENSITIVITY, -89.0, 89.0)

        fx, fy, fz = update_fps_camera(dt)

        gluLookAt(fps_pos[0], fps_pos[1], fps_pos[2],
                  fps_pos[0] + fx, fps_pos[1] + fy, fps_pos[2] + fz,
                  0.0, 1.0, 0.0)

    delta_x = 0
    delta_y = 0

    axes()
    example_object()

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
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
    if action == GLFW_PRESS:
        if key == GLFW_KEY_ESCAPE:
            glfwSetWindowShouldClose(window, GLFW_TRUE)
        elif key == GLFW_KEY_1:
            set_mode(MODE_OBJECT)
        elif key == GLFW_KEY_2:
            set_mode(MODE_ORBIT)
        elif key == GLFW_KEY_3:
            set_mode(MODE_FPS)
        keys_down.add(key)
    elif action == GLFW_RELEASE:
        keys_down.discard(key)


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old, first_mouse

    if first_mouse:
        mouse_x_pos_old = x_pos
        mouse_y_pos_old = y_pos
        first_mouse = False

    delta_x += x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y += y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == GLFW_PRESS else 0
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        right_mouse_button_pressed = 1 if action == GLFW_PRESS else 0


def main():
    global window_handle

    if not glfwInit():
        sys.exit(-1)

    window = glfwCreateWindow(400, 400, __file__, None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)
    window_handle = window

    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
    glfwSetCursorPosCallback(window, mouse_motion_callback)
    glfwSetMouseButtonCallback(window, mouse_button_callback)
    glfwSwapInterval(1)

    startup()
    update_mode_title()
    print_help()
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()