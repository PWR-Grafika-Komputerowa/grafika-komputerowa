import sys

import numpy as np
from glfw.GLFW import *
from OpenGL.GL import *

max_iter = 100
two_colors = False

view_cx, view_cy, view_half = -0.5, 0.0, 1.3
DEFAULT_VIEW = (-0.5, 0.0, 1.3)

fb_w, fb_h = 600, 600
image = None
dirty = True


def view_bounds():
    ar = fb_w / fb_h
    hx, hy = view_half * ar, view_half
    return view_cx - hx, view_cx + hx, view_cy - hy, view_cy + hy


def compute_image():
    global image
    x0, x1, y0, y1 = view_bounds()
    xs = np.linspace(x0, x1, fb_w)
    ys = np.linspace(y0, y1, fb_h)
    c = xs[np.newaxis, :] + 1j * ys[:, np.newaxis]

    z = np.zeros_like(c)
    escape = np.full(c.shape, max_iter)
    alive = np.ones(c.shape, dtype=bool)
    for k in range(max_iter):
        z[alive] = z[alive] ** 2 + c[alive]
        escaped = alive & (np.abs(z) > 2.0)
        escape[escaped] = k
        alive &= ~escaped

    img = np.zeros((fb_h, fb_w, 3), dtype=np.float32)
    if two_colors:
        img[~alive] = (1.0, 1.0, 1.0)
        img[alive] = (0.0, 0.0, 0.0)
    else:
        t = escape / max_iter
        img[..., 0] = 0.5 + 0.5 * np.cos(6.2832 * (t * 3 + 0.0))
        img[..., 1] = 0.5 + 0.5 * np.cos(6.2832 * (t * 3 + 0.33))
        img[..., 2] = 0.5 + 0.5 * np.cos(6.2832 * (t * 3 + 0.67))
        img[alive] = (0.0, 0.0, 0.0)
    image = (img * 255).astype(np.uint8)
    print(f"środek=({view_cx:.6f}, {view_cy:.6f}), skala={view_half:.2e}, iteracje={max_iter}")


def startup():
    update_viewport(None, 600, 600)
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)


def shutdown():
    pass


def render(time):
    global dirty
    if dirty:
        compute_image()
        dirty = False
    glClear(GL_COLOR_BUFFER_BIT)
    glRasterPos2f(-1.0, -1.0)
    glDrawPixels(fb_w, fb_h, GL_RGB, GL_UNSIGNED_BYTE, image)
    glFlush()


def update_viewport(window, width, height):
    global fb_w, fb_h, dirty
    fb_w, fb_h = max(width, 1), max(height, 1)
    glViewport(0, 0, fb_w, fb_h)
    dirty = True


def mouse_button_callback(window, button, action, mods):
    global view_cx, view_cy, view_half, dirty
    if action != GLFW_PRESS:
        return
    mx, my = glfwGetCursorPos(window)
    ww, wh = glfwGetWindowSize(window)
    x0, x1, y0, y1 = view_bounds()
    view_cx = x0 + (mx / ww) * (x1 - x0)
    view_cy = y1 - (my / wh) * (y1 - y0)
    if button == GLFW_MOUSE_BUTTON_LEFT:
        view_half /= 2.0
    elif button == GLFW_MOUSE_BUTTON_RIGHT:
        view_half *= 2.0
    dirty = True


def keyboard_key_callback(window, key, scancode, action, mods):
    global max_iter, two_colors, dirty, view_cx, view_cy, view_half
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return
    if key == GLFW_KEY_R:
        view_cx, view_cy, view_half = DEFAULT_VIEW
    elif key in (GLFW_KEY_EQUAL, GLFW_KEY_KP_ADD):
        max_iter = min(max_iter * 2, 3200)
    elif key in (GLFW_KEY_MINUS, GLFW_KEY_KP_SUBTRACT):
        max_iter = max(max_iter // 2, 25)
    elif key == GLFW_KEY_C:
        two_colors = not two_colors
    else:
        return
    dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.3 - zbior Mandelbrota", None, None)
    if not window:
        glfwTerminate()
        sys.exit(-1)
    glfwMakeContextCurrent(window)
    glfwSetFramebufferSizeCallback(window, update_viewport)
    glfwSetKeyCallback(window, keyboard_key_callback)
    glfwSetMouseButtonCallback(window, mouse_button_callback)
    glfwSwapInterval(1)

    startup()
    fb = glfwGetFramebufferSize(window)
    update_viewport(window, fb[0], fb[1])
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()
    glfwTerminate()


if __name__ == '__main__':
    main()
