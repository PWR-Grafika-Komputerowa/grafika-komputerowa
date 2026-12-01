import sys
import random

import numpy as np
from glfw.GLFW import *
from OpenGL.GL import *

PHI = [
    (-0.67, -0.02, 0.00, -0.18, 0.81, 10.00),
    ( 0.40,  0.40, 0.00, -0.10, 0.40,  0.00),
    (-0.40, -0.40, 0.00, -0.10, 0.40,  0.00),
    (-0.10,  0.00, 0.00,  0.44, 0.44, -2.00),
]
PHI_COLORS = [(0.1, 0.6, 0.1), (0.8, 0.5, 0.1), (0.2, 0.4, 0.9), (0.6, 0.3, 0.1)]

UNIFORM = [0.25, 0.25, 0.25, 0.25]
NONUNIFORM = [0.40, 0.25, 0.25, 0.10]

iterations = 200_000
probabilities = UNIFORM
seed = 1
skip_first = True
colored = True

points = None
colors = None
dirty = True

view_cx, view_cy, view_half = 0.0, 18.0, 24.0
DEFAULT_VIEW = (0.0, 18.0, 24.0)
win_w, win_h = 600, 600
left = right = bottom = top = 0.0


def generate_points():
    global points, colors
    rnd = random.Random(seed)
    x, y = 0.0, 0.0
    pts = np.empty((iterations, 2), dtype=np.float32)
    cols = np.empty((iterations, 3), dtype=np.float32)
    for k in range(iterations):
        i = rnd.choices(range(4), weights=probabilities)[0]
        a, b, c, d, e, f = PHI[i]
        x, y = a * x + b * y + c, d * x + e * y + f
        pts[k] = (x, y)
        cols[k] = PHI_COLORS[i] if colored else (0.1, 0.1, 0.1)
    if skip_first:
        pts, cols = pts[20:], cols[20:]
    points, colors = np.ascontiguousarray(pts), np.ascontiguousarray(cols)
    print(f"iteracje={iterations}, p={probabilities}, ziarno={seed}, pomijanie={skip_first}")


def apply_view():
    global left, right, bottom, top
    ar = win_w / win_h
    hx, hy = (view_half * ar, view_half) if ar >= 1 else (view_half, view_half / ar)
    left, right = view_cx - hx, view_cx + hx
    bottom, top = view_cy - hy, view_cy + hy
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(left, right, bottom, top, 1.0, -1.0)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def startup():
    update_viewport(None, 600, 600)
    glClearColor(1.0, 1.0, 1.0, 1.0)


def shutdown():
    pass


def render(time):
    global dirty
    if dirty:
        generate_points()
        dirty = False
    glClear(GL_COLOR_BUFFER_BIT)

    glEnableClientState(GL_VERTEX_ARRAY)
    glEnableClientState(GL_COLOR_ARRAY)
    glVertexPointer(2, GL_FLOAT, 0, points)
    glColorPointer(3, GL_FLOAT, 0, colors)
    glDrawArrays(GL_POINTS, 0, len(points))
    glDisableClientState(GL_COLOR_ARRAY)
    glDisableClientState(GL_VERTEX_ARRAY)
    glFlush()


def update_viewport(window, width, height):
    global win_w, win_h
    win_w, win_h = max(width, 1), max(height, 1)
    glViewport(0, 0, win_w, win_h)
    apply_view()


def mouse_button_callback(window, button, action, mods):
    global view_cx, view_cy, view_half
    if action != GLFW_PRESS:
        return
    mx, my = glfwGetCursorPos(window)
    ww, wh = glfwGetWindowSize(window)
    view_cx = left + (mx / ww) * (right - left)
    view_cy = top - (my / wh) * (top - bottom)
    if button == GLFW_MOUSE_BUTTON_LEFT:
        view_half /= 2.0
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        view_half *= 2.0
    apply_view()


def keyboard_key_callback(window, key, scancode, action, mods):
    global iterations, probabilities, seed, skip_first, colored, dirty
    global view_cx, view_cy, view_half
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
    elif key == GLFW_KEY_R:
        view_cx, view_cy, view_half = DEFAULT_VIEW
        apply_view()
    elif key in (GLFW_KEY_EQUAL, GLFW_KEY_KP_ADD):
        iterations = min(iterations * 10, 1_000_000)
        dirty = True
    elif key in (GLFW_KEY_MINUS, GLFW_KEY_KP_SUBTRACT):
        iterations = max(iterations // 10, 1_000)
        dirty = True
    elif key == GLFW_KEY_P:
        probabilities = NONUNIFORM if probabilities is UNIFORM else UNIFORM
        dirty = True
    elif key == GLFW_KEY_S:
        seed += 1
        dirty = True
    elif key == GLFW_KEY_T:
        skip_first = not skip_first
        dirty = True
    elif key == GLFW_KEY_K:
        colored = not colored
        dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.2 - IFS", None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)
    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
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
