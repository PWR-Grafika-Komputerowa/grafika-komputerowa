#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

R_MIN = 3.0
R_MAX = 25.0

MODES = ("fps", "orbit", "object")
current_mode_index = 0

# Stan kamery FPS (pierwszoosobowej)
fps_pos = [0.0, 0.0, 10.0]
fps_yaw = -90.0
fps_pitch = 0.0
fps_speed = 6.0
fps_sensitivity = 0.25
last_time = None
keys_pressed = set()
cursor_locked = False

# Stan kamery orbitalnej (z zadania 4.5)
cam_theta = 90.0
cam_phi = 0.0
R = 10.0

# Stan trybu obiektu (z zadania 3.5)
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
    print("Sterowanie (Zadanie 5.0):")
    print("  C                - zmiana trybu: fps -> orbit -> object (aktualnie: fps)")
    print("  [Tryb FPS]")
    print("    W/S/A/D        - poruszanie przód/tył/lewo/prawo")
    print("    Q/E            - ruch w dół / w górę")
    print("    Ruch myszą     - rozglądanie się (yaw/pitch)")
    print("    F              - zablokuj/odblokuj kursor dla swobodnego obrotu 360°")
    print("  [Tryb orbit / object]")
    print("    LPM / PPM      - obrót / zoom lub skalowanie")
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
    global fps_yaw, fps_pitch, last_time
    global cam_theta, cam_phi, R
    global obj_theta, obj_phi, scale
    global delta_x, delta_y

    if last_time is None:
        dt = 0.0
    else:
        dt = max(0.0, min(0.1, time - last_time))
    last_time = time

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    mode = MODES[current_mode_index]

    if mode == "fps":
        fps_yaw = (fps_yaw + delta_x * fps_sensitivity) % 360.0
        fps_pitch = max(-89.0, min(89.0, fps_pitch - delta_y * fps_sensitivity))

        delta_x = 0
        delta_y = 0

        yaw_rad = math.radians(fps_yaw)
        pitch_rad = math.radians(fps_pitch)

        front = [
            math.cos(yaw_rad) * math.cos(pitch_rad),
            math.sin(pitch_rad),
            math.sin(yaw_rad) * math.cos(pitch_rad),
        ]

        # Wektor w prawo w płaszczyźnie poziomej: front x (0, 1, 0)
        right_x = -front[2]
        right_z = front[0]
        right_len = math.hypot(right_x, right_z)
        if right_len > 1e-6:
            right_x /= right_len
            right_z /= right_len

        step = fps_speed * dt
        if GLFW_KEY_W in keys_pressed:
            fps_pos[0] += front[0] * step
            fps_pos[1] += front[1] * step
            fps_pos[2] += front[2] * step
        if GLFW_KEY_S in keys_pressed:
            fps_pos[0] -= front[0] * step
            fps_pos[1] -= front[1] * step
            fps_pos[2] -= front[2] * step
        if GLFW_KEY_D in keys_pressed:
            fps_pos[0] += right_x * step
            fps_pos[2] += right_z * step
        if GLFW_KEY_A in keys_pressed:
            fps_pos[0] -= right_x * step
            fps_pos[2] -= right_z * step
        if GLFW_KEY_E in keys_pressed:
            fps_pos[1] += step
        if GLFW_KEY_Q in keys_pressed:
            fps_pos[1] -= step

        gluLookAt(
            fps_pos[0], fps_pos[1], fps_pos[2],
            fps_pos[0] + front[0], fps_pos[1] + front[1], fps_pos[2] + front[2],
            0.0, 1.0, 0.0,
        )
    elif mode == "orbit":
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
    global current_mode_index, cursor_locked, mouse_x_pos_old, mouse_y_pos_old

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_C and action == GLFW_PRESS:
        current_mode_index = (current_mode_index + 1) % len(MODES)
        print(f"Aktywny tryb: {MODES[current_mode_index]}")
    elif key == GLFW_KEY_F and action == GLFW_PRESS:
        cursor_locked = not cursor_locked
        mouse_x_pos_old = None
        mouse_y_pos_old = None
        if window is not None:
            cursor_mode = GLFW_CURSOR_DISABLED if cursor_locked else GLFW_CURSOR_NORMAL
            glfwSetInputMode(window, GLFW_CURSOR, cursor_mode)
        print(f"Kursor: {'zablokowany' if cursor_locked else 'normalny'}")

    if action == GLFW_PRESS:
        keys_pressed.add(key)
    elif action == GLFW_RELEASE:
        keys_pressed.discard(key)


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
