#!/usr/bin/env python3
import math
import sys

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

N = 20

tab = [[[0.0] * 3 for i in range(N)] for j in range(N)]
norm = [[[0.0] * 3 for i in range(N)] for j in range(N)]

for i in range(N):
    u = i / (N - 1)
    for j in range(N):
        v = j / (N - 1)

        tab[i][j][0] = (
            -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
        ) * math.cos(math.pi * v)
        tab[i][j][1] = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
        tab[i][j][2] = (
            -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
        ) * math.sin(math.pi * v)

        xu = (-450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45) * math.cos(
            math.pi * v
        )
        xv = (
            math.pi
            * (90 * u**5 - 225 * u**4 + 270 * u**3 - 180 * u**2 + 45 * u)
            * math.sin(math.pi * v)
        )
        yu = 640 * u**3 - 960 * u**2 + 320 * u
        yv = 0.0
        zu = (-450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45) * math.sin(
            math.pi * v
        )
        zv = (
            -math.pi
            * (90 * u**5 - 225 * u**4 + 270 * u**3 - 180 * u**2 + 45 * u)
            * math.cos(math.pi * v)
        )

        nx = yu * zv - zu * yv
        ny = zu * xv - xu * zv
        nz = xu * yv - yu * xv
        length = math.sqrt(nx**2 + ny**2 + nz**2)

        if length == 0.0:
            norm[i][j][1] = 1.0 if u >= 0.5 else -1.0
        else:
            norm[i][j][0] = nx / length
            norm[i][j][1] = ny / length
            norm[i][j][2] = nz / length


viewer = [0.0, 0.0, 10.0]

theta = 0.0
phi = 0.0
R = 6.0
pix2angle = 1.0

left_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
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

light1_ambient = [0.0, 0.0, 0.1, 1.0]
light1_diffuse = [0.1, 0.1, 0.8, 1.0]
light1_specular = [1.0, 1.0, 1.0, 1.0]
light1_position = [-10.0, 0.0, 0.0, 1.0]

light_components = [light_ambient, light_diffuse, light_specular]
light_component_names = ["ambient", "diffuse", "specular"]
component = 0

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001


def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)


def shutdown():
    pass


def light_source(position, color):
    glDisable(GL_LIGHTING)
    glColor4fv(color)

    glTranslatef(position[0], position[1], position[2])

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)

    glTranslatef(-position[0], -position[1], -position[2])
    glEnable(GL_LIGHTING)


def egg():
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)
        for j in range(N):
            glNormal3fv(norm[i][j])
            glVertex3fv(tab[i][j])
            glNormal3fv(norm[i + 1][j])
            glVertex3fv(tab[i + 1][j])
        glEnd()


def print_component():
    part = component // 3
    channel = component % 3
    print(
        "{} {} = {:.1f}".format(
            light_component_names[part], "RGB"[channel], light_components[part][channel]
        )
    )


def change_component(delta):
    part = component // 3
    channel = component % 3
    value = light_components[part][channel] + delta
    light_components[part][channel] = min(max(value, 0.0), 1.0)
    print_component()


def render(time):
    global theta
    global phi
    global light_position
    global light1_position

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2], 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    theta_rad = theta * math.pi / 180.0
    phi_rad = phi * math.pi / 180.0

    light_position[0] = R * math.cos(theta_rad) * math.cos(phi_rad)
    light_position[1] = R * math.sin(phi_rad)
    light_position[2] = R * math.sin(theta_rad) * math.cos(phi_rad)

    light1_position[0] = -light_position[0]
    light1_position[1] = -light_position[1]
    light1_position[2] = -light_position[2]

    glLightfv(GL_LIGHT0, GL_POSITION, light_position)
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)

    egg()

    light_source(light_position, light_diffuse)
    light_source(light1_position, light1_diffuse)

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
    global component

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    if key == GLFW_KEY_C and action == GLFW_PRESS:
        component = (component + 1) % 9
        print_component()
    if key == GLFW_KEY_UP and action == GLFW_PRESS:
        change_component(0.1)
    if key == GLFW_KEY_DOWN and action == GLFW_PRESS:
        change_component(-0.1)


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global delta_y
    global mouse_x_pos_old
    global mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    delta_y = y_pos - mouse_y_pos_old
    mouse_x_pos_old = x_pos
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT and action == GLFW_PRESS:
        left_mouse_button_pressed = 1
    else:
        left_mouse_button_pressed = 0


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


if __name__ == "__main__":
    main()
