import sys
import random

import numpy as np
from glfw.GLFW import *
from OpenGL.GL import *

n = 7
roughness = 0.8
color_mode = True
distribution = "uniform"
smooth = True

display_list = None
dirty = True


def W(x):
    return 0.5 * (1.0 - roughness * x)


def Wc(x):
    return 0.25 * (1.0 - roughness * x)


def random_level():
    if distribution == "uniform":
        k = random.randint(0, 255)
    else:
        k = (random.randint(0, 255) + random.randint(0, 255) + random.randint(0, 255)) // 3
    return k / 255.0


def random_color():
    if color_mode:
        return np.array([random_level(), random_level(), random_level()])
    g = random_level()
    return np.array([g, g, g])


def generate_plasma():
    size = 2 ** n
    grid = np.zeros((size + 1, size + 1, 3))

    for (i, j) in [(0, 0), (0, size), (size, 0), (size, size)]:
        grid[i][j] = random_color()

    step = size
    while step > 1:
        half = step // 2
        x = step / size
        w, wc = W(x), Wc(x)

        def mid(ca, cb):
            return (1 - 2 * w) * random_color() + w * ca + w * cb

        for i in range(0, size, step):
            for j in range(0, size, step):
                c1 = grid[i][j]
                c2 = grid[i][j + step]
                c3 = grid[i + step][j]
                c4 = grid[i + step][j + step]

                grid[i][j + half] = mid(c1, c2)
                grid[i + half][j] = mid(c1, c3)
                grid[i + half][j + step] = mid(c2, c4)
                grid[i + step][j + half] = mid(c3, c4)

                grid[i + half][j + half] = (1 - 4 * wc) * random_color() + wc * (c1 + c2 + c3 + c4)
        step = half

    lo, hi = grid.min(axis=(0, 1)), grid.max(axis=(0, 1))
    grid = (grid - lo) / np.maximum(hi - lo, 1e-6)
    if not color_mode:
        grid[:, :, 1] = grid[:, :, 2] = grid[:, :, 0]
    return grid


def build_display_list():
    global display_list
    grid = generate_plasma()
    size = grid.shape[0] - 1
    cell = 180.0 / size

    if display_list is None:
        display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)
    glBegin(GL_TRIANGLES)
    for i in range(size):
        for j in range(size):
            for (a, b) in [(i, j), (i + 1, j), (i + 1, j + 1),
                           (i, j), (i + 1, j + 1), (i, j + 1)]:
                glColor3fv(grid[a][b])
                glVertex2f(-90.0 + b * cell, 90.0 - a * cell)
    glEnd()
    glEndList()

    mode = "barwny" if color_mode else "mono"
    print(f"n={n} ({size + 1}x{size + 1}), chropowatość={roughness:.1f}, {mode}, rozkład={distribution}")


def startup():
    update_viewport(None, 600, 600)
    glClearColor(0.5, 0.5, 0.5, 1.0)


def shutdown():
    pass


def render(time):
    global dirty
    if dirty:
        build_display_list()
        dirty = False
    glClear(GL_COLOR_BUFFER_BIT)
    glShadeModel(GL_SMOOTH if smooth else GL_FLAT)
    glCallList(display_list)
    glFlush()


def update_viewport(window, width, height):
    if width == 0:
        width = 1
    if height == 0:
        height = 1
    aspect_ratio = width / height

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()
    if width <= height:
        glOrtho(-100.0, 100.0, -100.0 / aspect_ratio, 100.0 / aspect_ratio, 1.0, -1.0)
    else:
        glOrtho(-100.0 * aspect_ratio, 100.0 * aspect_ratio, -100.0, 100.0, 1.0, -1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def keyboard_key_callback(window, key, scancode, action, mods):
    global n, roughness, color_mode, distribution, smooth, dirty
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return
    if key == GLFW_KEY_SPACE:
        pass
    elif key == GLFW_KEY_G:
        color_mode = not color_mode
    elif key == GLFW_KEY_D:
        distribution = "bell" if distribution == "uniform" else "uniform"
    elif key == GLFW_KEY_UP:
        n = min(n + 1, 9)
    elif key == GLFW_KEY_DOWN:
        n = max(n - 1, 2)
    elif key == GLFW_KEY_RIGHT:
        roughness = min(roughness + 0.1, 1.0)
    elif key == GLFW_KEY_LEFT:
        roughness = max(roughness - 0.1, 0.0)
    elif key == GLFW_KEY_F:
        smooth = not smooth
        return
    else:
        return
    dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.1 - fraktal plazmowy", None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)
    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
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
