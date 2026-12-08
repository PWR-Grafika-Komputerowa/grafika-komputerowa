import sys
import math
import numpy as np
from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Położenie świateł
R_light = 8.0
theta0 = 0.0
phi0 = 0.0
theta1 = 180.0
phi1 = 0.0

# Położenie kamery
viewer = [0.0, 0.0, 12.0]
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0

# Zmienne do zmiany wartości
selected_component = 0
selected_light_param = "ambient"

# Właściwości materiału
mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

# Światło 1
light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

# Światło 2
light_ambient_1 = [0.1, 0.0, 0.0, 1.0]
light_diffuse_1 = [1.0, 0.0, 0.0, 1.0]
light_specular_1 = [1.0, 1.0, 1.0, 1.0]
light_position_1 = [-10.0, 5.0, 0.0, 1.0]

# Współczynniki tłumienia
att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

# Jajko
N = 41
egg_vertices = np.zeros((N, N, 3), dtype=np.float32)
egg_normals = np.zeros((N, N, 3), dtype=np.float32)
show_normals = False
egg_list = None


def generate_egg():
    for i in range(N):
        u = i / (N - 1)
        for j in range(N):
            v = j / (N - 1)

            poly = -90 * u**5 + 225 * u**4 - 270 * u**3 + 180 * u**2 - 45 * u
            x = poly * math.cos(math.pi * v)
            y = 160 * u**4 - 320 * u**3 + 160 * u**2 - 5.0
            z = poly * math.sin(math.pi * v)
            egg_vertices[i][j] = [x, y, z]

            dpoly = -450 * u**4 + 900 * u**3 - 810 * u**2 + 360 * u - 45
            xu = dpoly * math.cos(math.pi * v)
            xv = -math.pi * poly * math.sin(math.pi * v)
            yu = 640 * u**3 - 960 * u**2 + 320 * u
            yv = 0.0
            zu = dpoly * math.sin(math.pi * v)
            zv = math.pi * poly * math.cos(math.pi * v)

            nx = yu * zv - zu * yv
            ny = zu * xv - xu * zv
            nz = xu * yv - yu * xv

            length = math.sqrt(nx * nx + ny * ny + nz * nz)
            if length > 1e-6:
                nx /= length
                ny /= length
                nz /= length
                if u > 0.5:
                    nx, ny, nz = -nx, -ny, -nz
            else:
                nx, ny, nz = 0.0, (1.0 if abs(u - 0.5) < 1e-6 else -1.0), 0.0

            egg_normals[i][j] = [nx, ny, nz]


def draw_egg():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        for j in range(N - 1):
            glNormal3fv(egg_normals[i][j])
            glVertex3fv(egg_vertices[i][j])

            glNormal3fv(egg_normals[i + 1][j])
            glVertex3fv(egg_vertices[i + 1][j])

            glNormal3fv(egg_normals[i][j + 1])
            glVertex3fv(egg_vertices[i][j + 1])

            glNormal3fv(egg_normals[i + 1][j])
            glVertex3fv(egg_vertices[i + 1][j])

            glNormal3fv(egg_normals[i + 1][j + 1])
            glVertex3fv(egg_vertices[i + 1][j + 1])

            glNormal3fv(egg_normals[i][j + 1])
            glVertex3fv(egg_vertices[i][j + 1])
    glEnd()


def draw_normals():
    glDisable(GL_LIGHTING)
    glColor3f(0.0, 1.0, 1.0)

    scale = 0.5
    glBegin(GL_LINES)
    for i in range(N):
        for j in range(N):
            vx, vy, vz = egg_vertices[i][j]
            nx, ny, nz = egg_normals[i][j]

            glVertex3f(vx, vy, vz)
            glVertex3f(vx + nx * scale, vy + ny * scale, vz + nz * scale)
    glEnd()

    glEnable(GL_LIGHTING)


def startup():
    global egg_list

    update_viewport(None, 400, 400)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient)
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse)
    glMaterialfv(GL_FRONT, GL_SPECULAR, mat_specular)
    glMaterialf(GL_FRONT, GL_SHININESS, mat_shininess)

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)

    generate_egg()

    egg_list = glGenLists(1)
    glNewList(egg_list, GL_COMPILE)
    draw_egg()
    glEndList()


def shutdown():
    if egg_list is not None:
        glDeleteLists(egg_list, 1)


def render(time):
    global theta0, phi0, theta1, phi1, delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta0 += delta_x * pix2angle
        phi0 += delta_y * pix2angle

    if right_mouse_button_pressed:
        theta1 += delta_x * pix2angle
        phi1 += delta_y * pix2angle

    light_position[0] = R_light * math.cos(math.radians(theta0)) * math.cos(math.radians(phi0))
    light_position[1] = R_light * math.sin(math.radians(phi0))
    light_position[2] = R_light * math.sin(math.radians(theta0)) * math.cos(math.radians(phi0))
    light_position[3] = 1.0

    light_position_1[0] = R_light * math.cos(math.radians(theta1)) * math.cos(math.radians(phi1))
    light_position_1[1] = R_light * math.sin(math.radians(phi1))
    light_position_1[2] = R_light * math.sin(math.radians(theta1)) * math.cos(math.radians(phi1))
    light_position_1[3] = 1.0

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
    glLightfv(GL_LIGHT0, GL_POSITION, light_position)

    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glLightfv(GL_LIGHT1, GL_AMBIENT, light_ambient_1)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light_diffuse_1)
    glLightfv(GL_LIGHT1, GL_SPECULAR, light_specular_1)
    glLightfv(GL_LIGHT1, GL_POSITION, light_position_1)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic)

    glCallList(egg_list)
    if show_normals:
        draw_normals()

    delta_x = 0
    delta_y = 0

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    if width > 0:
        pix2angle = 540.0 / width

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
    global selected_component, selected_light_param, show_normals

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)

    if action == GLFW_PRESS:
        if key == GLFW_KEY_1:
            selected_component = 0
            print("Składowa: R")
        elif key == GLFW_KEY_2:
            selected_component = 1
            print("Składowa: G")
        elif key == GLFW_KEY_3:
            selected_component = 2
            print("Składowa: B")

        elif key == GLFW_KEY_A:
            selected_light_param = "ambient"
            print("Parametr: AMBIENT")
        elif key == GLFW_KEY_D:
            selected_light_param = "diffuse"
            print("Parametr: DIFFUSE")
        elif key == GLFW_KEY_S:
            selected_light_param = "specular"
            print("Parametr: SPECULAR")
        elif key == GLFW_KEY_N:
            show_normals = not show_normals
            print(f"Widoczność wektorów normalnych: {show_normals}")

        elif key in (GLFW_KEY_UP, GLFW_KEY_DOWN):
            step = 0.1 if key == GLFW_KEY_UP else -0.1

            if selected_light_param == "ambient":
                target = light_ambient
            elif selected_light_param == "diffuse":
                target = light_diffuse
            else:
                target = light_specular

            new_val = round(target[selected_component] + step, 1)
            target[selected_component] = max(0.0, min(1.0, new_val))
            print(f"{selected_light_param.upper()} -> {target[:3]}")


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed
    global mouse_x_pos_old, mouse_y_pos_old

    if action == GLFW_PRESS:
        mouse_x_pos_old, mouse_y_pos_old = glfwGetCursorPos(window)

    if button == GLFW_MOUSE_BUTTON_LEFT:
        left_mouse_button_pressed = 1 if action == GLFW_PRESS else 0

    if button == GLFW_MOUSE_BUTTON_RIGHT:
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