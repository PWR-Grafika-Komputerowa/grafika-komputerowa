#!/usr/bin/env python3
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

theta = 0.0
pix2angle = 1.0

left_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 100.0

# swiatlo 0 
light_ambient = [0.0, 0.05, 0.1, 1.0]
light_diffuse = [0.0, 0.7, 1.0, 1.0]
light_specular = [0.6, 0.95, 1.0, 1.0]
light_position = [-10.0, 3.0, 8.0, 1.0]

# swiatlo 1 
light1_ambient = [0.1, 0.0, 0.0, 1.0]
light1_diffuse = [1.0, 0.15, 0.0, 1.0]
light1_specular = [1.0, 0.5, 0.3, 1.0]
light1_position = [10.0, -2.0, 4.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

COMPONENT_NAMES = ["ambient", "diffuse", "specular"]
CHANNEL_NAMES = ["R", "G", "B"]
LIGHT_ARRAYS = {
    "ambient": light_ambient,
    "diffuse": light_diffuse,
    "specular": light_specular,
}
LIGHT_ENUMS = {
    "ambient": GL_AMBIENT,
    "diffuse": GL_DIFFUSE,
    "specular": GL_SPECULAR,
}

selected_component = "ambient"
selected_channel = 0
COLOR_STEP = 0.1

window_handle = None


def update_title():
    if window_handle is None:
        return
    title = "%s,   kanał %s   |   ambient=%s;   specular=%s;   diffuse=%s" % (
        selected_component, CHANNEL_NAMES[selected_channel],
        [round(v, 1) for v in light_ambient[:3]],
        [round(v, 1) for v in light_specular[:3]],
        [round(v, 1) for v in light_diffuse[:3]])
    glfwSetWindowTitle(window_handle, title)


def apply_light_component(component):
    glLightfv(GL_LIGHT0, LIGHT_ENUMS[component], LIGHT_ARRAYS[component])


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    # swiatlo 0
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    # swiatlo 1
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

    print("Sterowanie: a/s/d - ambient/specular/diffuse, "
          "q - kanał R/G/B, scroll - wartość +/-0.1")
    update_title()


def shutdown():
    pass


def render(time):
    global theta

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluSphere(quadric, 3.0, 24, 24)
    gluDeleteQuadric(quadric)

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
    global selected_component, selected_channel

    if action != GLFW_PRESS:
        return

    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_A:
        selected_component = "ambient"
        update_title()
    elif key == GLFW_KEY_S:
        selected_component = "specular"
        update_title()
    elif key == GLFW_KEY_D:
        selected_component = "diffuse"
        update_title()
    elif key == GLFW_KEY_Q:
        selected_channel = (selected_channel + 1) % 3
        update_title()


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global mouse_x_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT and action == GLFW_PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0


def scroll_callback(window, x_offset, y_offset):
    if y_offset == 0:
        return

    arr = LIGHT_ARRAYS[selected_component]
    step = COLOR_STEP if y_offset > 0 else -COLOR_STEP
    new_value = arr[selected_channel] + step
    arr[selected_channel] = round(min(1.0, max(0.0, new_value)), 1)

    apply_light_component(selected_component)
    update_title()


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
    glfwSetScrollCallback(window, scroll_callback)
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