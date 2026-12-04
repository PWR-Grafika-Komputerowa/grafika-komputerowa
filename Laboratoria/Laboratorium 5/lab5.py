#!/usr/bin/env python3
import sys
import math


from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *

N = 20
vertices = [[[0.0 for _ in range(3)] for _ in range(N)] for _ in range(N)]

normals = [[[0.0 for _ in range(3)] for _ in range(N)] for _ in range(N)]

viewer = [0.0, 0.0, 20.0]

wybrana = 0

theta = 0.0
phi = 0.0
pix2angle = 1.0

left_mouse_button_pressed = 0
mouse_x_pos_old = 0
delta_x = 0
mouse_y_pos_old = 0
delta_y = 0

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [10.0, 0.0, 10.0, 1.0]

light_ambient2 = [0.1, 0.1, 0.0, 1.0]
light_diffuse2 = [0.7, 0.0, 0.5, 1.0]
light_specular2 = [1.0, 1.0, 1.0, 1.0]
light_position2 = [-10.0, 0.0, 10.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

def generate_egg():
    for i in range(N):
        for j in range(N):
            u = i / (N - 1)
            v = j / (N - 1)

            poly = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u

            vertices[i][j][0] = poly * math.cos(math.pi * v)
            vertices[i][j][1] = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5
            vertices[i][j][2] = poly * math.sin(math.pi * v)

            xu = (-450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45) * math.cos(math.pi * v)
            xv = math.pi * (90 * u**5 - 225 * u**4 + 270 * u**3 - 180 * u**2 + 45 * u) * math.sin(math.pi * v)
            yu = 640 * u**3 - 960 * u**2 + 320 * u
            yv = 0
            zu = (-450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45) * math.sin(math.pi * v)
            zv = -math.pi * (90 * u**5 - 225 * u**4 + 270 * u**3 - 180 * u**2 + 45 * u) * math.cos(math.pi * v)

            nx = yu*zv - zu*yv
            ny = zu*xv - xu*zv
            nz = xu*yv - yu*xv

            dlugosc = math.sqrt(nx**2 + ny**2 + nz**2)

            if not dlugosc == 0:
                nx = nx / dlugosc
                ny = ny / dlugosc
                nz = nz / dlugosc
            else:
                nx = 0.0
                ny = -1.0
                nz = 0.0

            if u > 0.5:
                nx = -nx
                ny = -ny
                nz = -nz


            normals[i][j] = [nx, ny, nz]



def draw_egg_triangles():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            vertex(i, j)
            vertex(i + 1, j)
            vertex(i, j + 1)

            vertex(i, j + 1)
            vertex(i + 1, j)
            vertex(i + 1, j + 1)
    glEnd()

def vertex(i, j):
    glNormal3fv(normals[i][j])
    glVertex3fv(vertices[i][j])

def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)

    generate_egg()

    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightfv(GL_LIGHT1, GL_AMBIENT, light_ambient2)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light_diffuse2)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light_specular2)
    glLightfv(GL_LIGHT1, GL_POSITION, light_position2)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)


def shutdown():
    pass


def render(time):
    global theta, phi

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    xs = 9.0 * math.cos(math.radians(theta)) * math.cos(math.radians(phi))
    ys = 9.0 * math.sin(math.radians(phi))
    zs = 9.0 * math.sin(math.radians(theta)) * math.cos(math.radians(phi))

    glLightfv(GL_LIGHT0, GL_POSITION, [xs, ys, zs, 1.0])

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    draw_egg_triangles()
    gluDeleteQuadric(quadric)

    glPushMatrix()
    glTranslatef(xs, ys, zs)
    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_LINE)
    gluSphere(quadric, 0.5, 6, 5)
    gluDeleteQuadric(quadric)
    glPopMatrix()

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
    global light_diffuse2, wybrana
    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    if key == GLFW_KEY_1 and action == GLFW_PRESS:
        print("CZERWONYYYYY")
        wybrana = 0
    if key == GLFW_KEY_2 and action == GLFW_PRESS:
        print("ZIELONYY")
        wybrana = 1
    if key == GLFW_KEY_3 and action == GLFW_PRESS:
        print("NEBIESKIIIIIII")
        wybrana = 2
    if key == GLFW_KEY_UP and (action == GLFW_PRESS or action == GLFW_REPEAT):
        light_diffuse2[wybrana] = min(1.0, light_diffuse2[wybrana] + 0.1)
        print(round(light_diffuse2[wybrana], 1))
        glLightfv(GL_LIGHT1, GL_DIFFUSE, light_diffuse2)

    if key == GLFW_KEY_DOWN and (action == GLFW_PRESS or action == GLFW_REPEAT):
        light_diffuse2[wybrana] = max(0.0, light_diffuse2[wybrana] - 0.1)
        print(round(light_diffuse2[wybrana], 1))
        glLightfv(GL_LIGHT1, GL_DIFFUSE, light_diffuse2)


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x
    global mouse_x_pos_old
    global delta_y
    global mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old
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


if __name__ == '__main__':
    main()
