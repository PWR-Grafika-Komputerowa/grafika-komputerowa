import sys
import math
import random

from glfw.GLFW import *
from OpenGL.GL import *

depth = 4
random_colors = False
smooth = True
color_seed = 0
display_list = None
dirty = True


def koch_segment(ax, ay, bx, by, level, out):
    if level == 0:
        out.append((ax, ay))
        return
    dx, dy = (bx - ax) / 3.0, (by - ay) / 3.0
    p1 = (ax + dx, ay + dy)
    p2 = (ax + 2 * dx, ay + 2 * dy)
    ang = -math.pi / 3
    peak = (p1[0] + dx * math.cos(ang) - dy * math.sin(ang),
            p1[1] + dx * math.sin(ang) + dy * math.cos(ang))
    koch_segment(ax, ay, *p1, level - 1, out)
    koch_segment(*p1, *peak, level - 1, out)
    koch_segment(*peak, *p2, level - 1, out)
    koch_segment(*p2, bx, by, level - 1, out)


def snowflake_points():
    r = 80.0
    verts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (90, 210, 330)]
    pts = []
    for i in range(3):
        ax, ay = verts[i]
        bx, by = verts[(i + 1) % 3]
        koch_segment(ax, ay, bx, by, depth, pts)
    return pts


def hue_to_rgb(h):
    return (0.5 + 0.5 * math.cos(2 * math.pi * h),
            0.5 + 0.5 * math.cos(2 * math.pi * (h - 1 / 3)),
            0.5 + 0.5 * math.cos(2 * math.pi * (h - 2 / 3)))


def build_display_list():
    global display_list
    pts = snowflake_points()
    rnd = random.Random(color_seed)

    if display_list is None:
        display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)

    glBegin(GL_TRIANGLE_FAN)
    glColor3f(1.0, 1.0, 1.0)
    glVertex2f(0.0, 0.0)
    for k, (x, y) in enumerate(pts + [pts[0]]):
        if random_colors:
            glColor3f(rnd.random(), rnd.random(), rnd.random())
        else:
            glColor3fv(hue_to_rgb(k / len(pts)))
        glVertex2f(x, y)
    glEnd()

    glColor3f(0.0, 0.0, 0.0)
    glBegin(GL_LINE_LOOP)
    for (x, y) in pts:
        glVertex2f(x, y)
    glEnd()

    glEndList()
    print(f"poziom={depth}, punktów krzywej={len(pts)}")


def startup():
    update_viewport(None, 600, 600)
    glClearColor(0.85, 0.9, 1.0, 1.0)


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
    global depth, random_colors, smooth, color_seed, dirty
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return
    if key == GLFW_KEY_UP:
        depth = min(depth + 1, 7)
    elif key == GLFW_KEY_DOWN:
        depth = max(depth - 1, 0)
    elif key == GLFW_KEY_C:
        random_colors = not random_colors
    elif key == GLFW_KEY_SPACE:
        color_seed += 1
    elif key == GLFW_KEY_F:
        smooth = not smooth
        return
    else:
        return
    dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.4 - platek Kocha", None, None)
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
