import sys
import random

from glfw.GLFW import *
from OpenGL.GL import *

method = 1
depth = 5
n_points = 50_000
color_seed = 0
display_list = None
dirty = True

A = (-90.0, -78.0)
B = (90.0, -78.0)
C = (0.0, 77.9)


def midpoint(p, q):
    return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def draw_sierpinski(a, b, c, level, rnd):
    if level == 0:
        glBegin(GL_TRIANGLES)
        for p in (a, b, c):
            glColor3f(rnd.random(), rnd.random(), rnd.random())
            glVertex2f(*p)
        glEnd()
        return
    ab, bc, ca = midpoint(a, b), midpoint(b, c), midpoint(c, a)
    draw_sierpinski(a, ab, ca, level - 1, rnd)
    draw_sierpinski(ab, b, bc, level - 1, rnd)
    draw_sierpinski(ca, bc, c, level - 1, rnd)


def draw_chaos_game(rnd):
    corners = [A, B, C]
    corner_colors = [(rnd.random(), rnd.random(), rnd.random()) for _ in range(3)]
    x, y = 0.0, 0.0
    r, g, b = 1.0, 1.0, 1.0
    glBegin(GL_POINTS)
    for k in range(n_points):
        i = rnd.randrange(3)
        x, y = (x + corners[i][0]) / 2.0, (y + corners[i][1]) / 2.0
        cr, cg, cb = corner_colors[i]
        r, g, b = (r + cr) / 2.0, (g + cg) / 2.0, (b + cb) / 2.0
        if k > 10:
            glColor3f(r, g, b)
            glVertex2f(x, y)
    glEnd()


def build_display_list():
    global display_list
    rnd = random.Random(color_seed)
    if display_list is None:
        display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)
    if method == 1:
        draw_sierpinski(A, B, C, depth, rnd)
    else:
        draw_chaos_game(rnd)
    glEndList()
    if method == 1:
        print(f"metoda 1 (rekurencja), poziom={depth}")
    else:
        print(f"metoda 2 (gra w chaos), punktów={n_points}")


def startup():
    update_viewport(None, 600, 600)
    glClearColor(0.15, 0.15, 0.15, 1.0)


def shutdown():
    pass


def render(time):
    global dirty
    if dirty:
        build_display_list()
        dirty = False
    glClear(GL_COLOR_BUFFER_BIT)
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
    global method, depth, n_points, color_seed, dirty
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return
    if key == GLFW_KEY_M:
        method = 2 if method == 1 else 1
    elif key == GLFW_KEY_UP:
        if method == 1:
            depth = min(depth + 1, 8)
        else:
            n_points = min(n_points * 2, 800_000)
    elif key == GLFW_KEY_DOWN:
        if method == 1:
            depth = max(depth - 1, 0)
        else:
            n_points = max(n_points // 2, 1_000)
    elif key == GLFW_KEY_SPACE:
        color_seed += 1
    else:
        return
    dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.5 - trojkat Sierpinskiego", None, None)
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
