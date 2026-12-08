import sys
import math
import numpy as np
from glfw.GLFW import *
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

viewer = [0.0, 0.0, 12.0]

theta = 0.0
phi = 0.0
pix2angle = 1.0

left_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0

show_walls = [True, True, True, True, True]

textures = []
current_texture = 0

egg_list = None

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.2, 0.2, 0.2, 1.0]
light_diffuse = [1.0, 1.0, 1.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

N = 41
egg_vertices = [[None] * N for _ in range(N)]
egg_normals = [[None] * N for _ in range(N)]
egg_tex_coords = [[None] * N for _ in range(N)]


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
                if abs(u - 0.5) < 1e-6:
                    nx, ny, nz = 0.0, 1.0, 0.0
                else:
                    nx, ny, nz = 0.0, -1.0, 0.0

            egg_normals[i][j] = [nx, ny, nz]

            if u <= 0.5:
                tex_u = v * 0.5
                tex_v = u * 2.0
            else:
                tex_u = 0.5 + v * 0.5
                tex_v = (1.0 - u) * 2.0

            egg_tex_coords[i][j] = [tex_u, tex_v]


def draw_egg():
    glBegin(GL_TRIANGLES)
    for i in range(N - 1):
        u_mid = (i + 0.5) / (N - 1)
        for j in range(N - 1):
            if u_mid < 0.5:
                glTexCoord2fv(egg_tex_coords[i][j])
                glNormal3fv(egg_normals[i][j])
                glVertex3fv(egg_vertices[i][j])

                glTexCoord2fv(egg_tex_coords[i + 1][j])
                glNormal3fv(egg_normals[i + 1][j])
                glVertex3fv(egg_vertices[i + 1][j])

                glTexCoord2fv(egg_tex_coords[i][j + 1])
                glNormal3fv(egg_normals[i][j + 1])
                glVertex3fv(egg_vertices[i][j + 1])

                glTexCoord2fv(egg_tex_coords[i + 1][j])
                glNormal3fv(egg_normals[i + 1][j])
                glVertex3fv(egg_vertices[i + 1][j])

                glTexCoord2fv(egg_tex_coords[i + 1][j + 1])
                glNormal3fv(egg_normals[i + 1][j + 1])
                glVertex3fv(egg_vertices[i + 1][j + 1])

                glTexCoord2fv(egg_tex_coords[i][j + 1])
                glNormal3fv(egg_normals[i][j + 1])
                glVertex3fv(egg_vertices[i][j + 1])
            else:

                glTexCoord2fv(egg_tex_coords[i][j])
                glNormal3fv(egg_normals[i][j])
                glVertex3fv(egg_vertices[i][j])

                glTexCoord2fv(egg_tex_coords[i][j + 1])
                glNormal3fv(egg_normals[i][j + 1])
                glVertex3fv(egg_vertices[i][j + 1])

                glTexCoord2fv(egg_tex_coords[i + 1][j])
                glNormal3fv(egg_normals[i + 1][j])
                glVertex3fv(egg_vertices[i + 1][j])

                glTexCoord2fv(egg_tex_coords[i + 1][j])
                glNormal3fv(egg_normals[i + 1][j])
                glVertex3fv(egg_vertices[i + 1][j])

                glTexCoord2fv(egg_tex_coords[i][j + 1])
                glNormal3fv(egg_normals[i][j + 1])
                glVertex3fv(egg_vertices[i][j + 1])

                glTexCoord2fv(egg_tex_coords[i + 1][j + 1])
                glNormal3fv(egg_normals[i + 1][j + 1])
                glVertex3fv(egg_vertices[i + 1][j + 1])
    glEnd()


def draw_pyramid():
    glBegin(GL_TRIANGLES)

    if show_walls[0]:
        glNormal3f(0.0, 0.0, -1.0)
        glTexCoord2f(0.0, 0.0)
        glVertex3f(-5.0, -5.0, 0.0)
        glTexCoord2f(1.0, 1.0)
        glVertex3f(5.0, 5.0, 0.0)
        glTexCoord2f(1.0, 0.0)
        glVertex3f(5.0, -5.0, 0.0)

        glTexCoord2f(0.0, 0.0)
        glVertex3f(-5.0, -5.0, 0.0)
        glTexCoord2f(0.0, 1.0)
        glVertex3f(-5.0, 5.0, 0.0)
        glTexCoord2f(1.0, 1.0)
        glVertex3f(5.0, 5.0, 0.0)

    if show_walls[1]:
        glNormal3f(0.0, -0.707, 0.707)
        glTexCoord2f(0.0, 0.0)
        glVertex3f(-5.0, -5.0, 0.0)
        glTexCoord2f(1.0, 0.0)
        glVertex3f(5.0, -5.0, 0.0)
        glTexCoord2f(0.5, 0.5)
        glVertex3f(0.0, 0.0, 5.0)

    if show_walls[2]:
        glNormal3f(0.707, 0.0, 0.707)
        glTexCoord2f(1.0, 0.0)
        glVertex3f(5.0, -5.0, 0.0)
        glTexCoord2f(1.0, 1.0)
        glVertex3f(5.0, 5.0, 0.0)
        glTexCoord2f(0.5, 0.5)
        glVertex3f(0.0, 0.0, 5.0)

    if show_walls[3]:
        glNormal3f(0.0, 0.707, 0.707)
        glTexCoord2f(1.0, 1.0)
        glVertex3f(5.0, 5.0, 0.0)
        glTexCoord2f(0.0, 1.0)
        glVertex3f(-5.0, 5.0, 0.0)
        glTexCoord2f(0.5, 0.5)
        glVertex3f(0.0, 0.0, 5.0)

    if show_walls[4]:
        glNormal3f(-0.707, 0.0, 0.707)
        glTexCoord2f(0.0, 1.0)
        glVertex3f(-5.0, 5.0, 0.0)
        glTexCoord2f(0.0, 0.0)
        glVertex3f(-5.0, -5.0, 0.0)
        glTexCoord2f(0.5, 0.5)
        glVertex3f(0.0, 0.0, 5.0)

    glEnd()


def apply_texture(tex_idx):
    img = textures[tex_idx]
    glTexImage2D(
        GL_TEXTURE_2D, 0, 3, img.size[0], img.size[1], 0,
        GL_RGB, GL_UNSIGNED_BYTE, img.tobytes("raw", "RGB", 0, -1)
    )


def startup():
    global egg_list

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

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_CULL_FACE)
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    textures.append(Image.open("tekstura.tga").convert("RGB"))
    textures.append(Image.open("cats.tga").convert("RGB"))
    apply_texture(current_texture)

    generate_egg()

    egg_list = glGenLists(1)
    glNewList(egg_list, GL_COMPILE)
    draw_egg()
    glEndList()


def shutdown():
    if egg_list is not None:
        glDeleteLists(egg_list, 1)


def render(time):
    global theta, phi, delta_x, delta_y

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi += delta_y * pix2angle

    glRotatef(theta, 0.0, 1.0, 0.0)
    glRotatef(phi, 1.0, 0.0, 0.0)

    glCallList(egg_list)
    # draw_pyramid()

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
    global current_texture, show_walls

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)

    if action == GLFW_PRESS:
        if key == GLFW_KEY_T:
            current_texture = (current_texture + 1) % len(textures)
            apply_texture(current_texture)
            print(f"Aktywna tekstura: {current_texture + 1}")

        # Przełączanie widoczności ścian dla ostrosłupa (klawisze 1-5)
        elif GLFW_KEY_1 <= key <= GLFW_KEY_5:
            wall_idx = key - GLFW_KEY_1
            show_walls[wall_idx] = not show_walls[wall_idx]
            print(f"Ściana {wall_idx + 1}: {'widoczna' if show_walls[wall_idx] else 'ukryta'}")


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old
    mouse_y_pos_old = y_pos


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed

    if button == GLFW_MOUSE_BUTTON_LEFT:
        if action == GLFW_PRESS:
            left_mouse_button_pressed = 1
        elif action == GLFW_RELEASE:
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