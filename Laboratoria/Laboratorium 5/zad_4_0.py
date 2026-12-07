#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 12.0]

R = 6.0
light0_theta = 60.0
light0_phi = 20.0
light1_theta = 135.0
light1_phi = 30.0
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = None
mouse_y_pos_old = None
delta_x = 0
delta_y = 0

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

light1_ambient = [0.0, 0.05, 0.15, 1.0]
light1_diffuse = [0.0, 0.4, 0.9, 1.0]
light1_specular = [0.6, 0.8, 1.0, 1.0]
light1_position = [-8.0, 5.0, 6.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

EDITABLE_COMPONENTS = (
    ("ambient R", light_ambient, 0),
    ("ambient G", light_ambient, 1),
    ("ambient B", light_ambient, 2),
    ("diffuse R", light_diffuse, 0),
    ("diffuse G", light_diffuse, 1),
    ("diffuse B", light_diffuse, 2),
    ("specular R", light_specular, 0),
    ("specular G", light_specular, 1),
    ("specular B", light_specular, 2),
)
selected_component = 0
light1_enabled = True


def spherical_to_cartesian(r, theta_deg, phi_deg):
    theta_rad = math.radians(theta_deg)
    phi_rad = math.radians(phi_deg)
    x = r * math.cos(theta_rad) * math.cos(phi_rad)
    y = r * math.sin(phi_rad)
    z = r * math.sin(theta_rad) * math.cos(phi_rad)
    return x, y, z


def draw_light_marker(x, y, z):
    glPushMatrix()
    glTranslatef(x, y, z)
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glPopMatrix()


def print_light_state():
    name, vec, idx = EDITABLE_COMPONENTS[selected_component]
    print(
        f"[GL_LIGHT0] Wybrana składowa: {name} = {vec[idx]:.1f} | "
        f"ambient={light_ambient[:3]}, diffuse={light_diffuse[:3]}, "
        f"specular={light_specular[:3]} | GL_LIGHT1={'ON' if light1_enabled else 'OFF'}"
    )


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)

    print("Sterowanie (Zadanie 4.0):")
    print("  LPM + ruch myszą - ruch źródła GL_LIGHT0 wokół sfery")
    print("  PPM + ruch myszą - ruch źródła GL_LIGHT1 wokół sfery")
    print("  C / TAB, 1/2/3   - wybór składowej koloru GL_LIGHT0")
    print("  Strzałki góra/dół- zmiana składowej (+/- 0.1)")
    print("  L                - włącz/wyłącz GL_LIGHT1")
    print("  ESC              - wyjście")
    print_light_state()


def shutdown():
    pass


def render(time):
    global light0_theta, light0_phi, light1_theta, light1_phi
    global delta_x, delta_y
    global light_position, light1_position

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        light0_theta = (light0_theta + delta_x * pix2angle) % 360.0
        light0_phi = (light0_phi + delta_y * pix2angle) % 360.0

    if right_mouse_button_pressed:
        light1_theta = (light1_theta + delta_x * pix2angle) % 360.0
        light1_phi = (light1_phi + delta_y * pix2angle) % 360.0

    delta_x = 0
    delta_y = 0

    x0, y0, z0 = spherical_to_cartesian(R, light0_theta, light0_phi)
    x1, y1, z1 = spherical_to_cartesian(R, light1_theta, light1_phi)
    light_position = [x0, y0, z0, 1.0]
    light1_position = [x1, y1, z1, 1.0]

    # Pozycje świateł muszą być ustawione przed translacjami wizualizacji źródeł
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)
    if light1_enabled:
        glEnable(GL_LIGHT1)
    else:
        glDisable(GL_LIGHT1)

    draw_light_marker(x0, y0, z0)
    if light1_enabled:
        draw_light_marker(x1, y1, z1)

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluSphere(quadric, 3.0, 20, 20)
    gluDeleteQuadric(quadric)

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
    global selected_component, light1_enabled

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return

    if action == GLFW_PRESS:
        if key in (GLFW_KEY_C, GLFW_KEY_TAB):
            selected_component = (selected_component + 1) % len(EDITABLE_COMPONENTS)
            print_light_state()
        elif key == GLFW_KEY_1:
            selected_component = 0
            print_light_state()
        elif key == GLFW_KEY_2:
            selected_component = 3
            print_light_state()
        elif key == GLFW_KEY_3:
            selected_component = 6
            print_light_state()
        elif key == GLFW_KEY_L:
            light1_enabled = not light1_enabled
            print_light_state()

    if action in (GLFW_PRESS, GLFW_REPEAT):
        if key in (GLFW_KEY_UP, GLFW_KEY_EQUAL, GLFW_KEY_KP_ADD):
            _, vec, idx = EDITABLE_COMPONENTS[selected_component]
            vec[idx] = round(min(1.0, vec[idx] + 0.1), 1)
            print_light_state()
        elif key in (GLFW_KEY_DOWN, GLFW_KEY_MINUS, GLFW_KEY_KP_SUBTRACT):
            _, vec, idx = EDITABLE_COMPONENTS[selected_component]
            vec[idx] = round(max(0.0, vec[idx] - 0.1), 1)
            print_light_state()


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
