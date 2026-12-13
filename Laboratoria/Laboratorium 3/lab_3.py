import math
import random

import glfw
from OpenGL.GL import *

TASK = 2

N = 31

vertices = [
    [[0.0, 0.0, 0.0] for j in range(N)]
    for i in range(N)
]

colors = [
    [[0.0, 0.0, 0.0] for j in range(N)]
    for i in range(N)
]


def build_egg():
    u_values = [i / (N - 1) for i in range(N)]
    v_values = [j / (N - 1) for j in range(N)]

    shared_colors = {}

    for i, u in enumerate(u_values):
        radius = (
            -90 * u**5
            + 225 * u**4
            - 270 * u**3
            + 180 * u**2
            - 45 * u
        )

        y = (
            160 * u**4
            - 320 * u**3
            + 160 * u**2
            - 5
        )

        for j, v in enumerate(v_values):
            x = radius * math.cos(math.pi * v)
            z = radius * math.sin(math.pi * v)

            vertices[i][j] = [x, y, z]


            key = (round(x, 8), round(y, 8), round(z, 8))

            if key not in shared_colors:
                shared_colors[key] = (
                    random.random(),
                    random.random(),
                    random.random(),
                )

            colors[i][j] = shared_colors[key]


def axes():
    glBegin(GL_LINES)

    glColor3f(1.0, 0.0, 0.0)
    glVertex3f(-5.0, 0.0, 0.0)
    glVertex3f(5.0, 0.0, 0.0)

    glColor3f(0.0, 1.0, 0.0)
    glVertex3f(0.0, -5.0, 0.0)
    glVertex3f(0.0, 5.0, 0.0)

    glColor3f(0.0, 0.0, 1.0)
    glVertex3f(0.0, 0.0, -5.0)
    glVertex3f(0.0, 0.0, 5.0)

    glEnd()


def spin(angle):
    glRotatef(angle, 1.0, 0.0, 0.0)
    glRotatef(angle, 0.0, 1.0, 0.0)
    glRotatef(angle, 0.0, 0.0, 1.0)


def draw_points():
    glColor3f(1.0, 1.0, 0.0)
    glPointSize(3.0)

    glBegin(GL_POINTS)

    for i in range(N):
        for j in range(N):
            glVertex3f(*vertices[i][j])

    glEnd()


def draw_lines():
    glColor3f(1.0, 1.0, 0.0)

    glBegin(GL_LINES)

    for i in range(N):
        for j in range(N):
            if i + 1 < N:
                glVertex3f(*vertices[i][j])
                glVertex3f(*vertices[i + 1][j])

            if j + 1 < N:
                glVertex3f(*vertices[i][j])
                glVertex3f(*vertices[i][j + 1])

    glEnd()


def emit_vertex(i, j):
    glColor3f(*colors[i][j])
    glVertex3f(*vertices[i][j])


def draw_triangles():
    glBegin(GL_TRIANGLES)

    for i in range(N - 1):
        for j in range(N - 1):
            emit_vertex(i, j)
            emit_vertex(i + 1, j)
            emit_vertex(i, j + 1)

            emit_vertex(i + 1, j)
            emit_vertex(i + 1, j + 1)
            emit_vertex(i, j + 1)

    glEnd()


def draw_triangle_strips():
    for i in range(N - 1):
        glBegin(GL_TRIANGLE_STRIP)

        for j in range(N):
            emit_vertex(i, j)
            emit_vertex(i + 1, j)

        glEnd()


def build_torus(R=0.85, r=0.22, segments=32):
    points = []
    torus_colors = []

    for i in range(segments):
        u = i / segments
        row = []
        color_row = []

        for j in range(segments):
            v = j / segments

            x = (R + r * math.cos(2 * math.pi * v)) * \
                math.cos(2 * math.pi * u)

            y = (R + r * math.cos(2 * math.pi * v)) * \
                math.sin(2 * math.pi * u)

            z = r * math.sin(2 * math.pi * v)

            row.append((x, y, z))

            color_row.append((
                random.random(),
                random.random(),
                random.random(),
            ))

        points.append(row)
        torus_colors.append(color_row)

    return points, torus_colors


def draw_torus(points, torus_colors):
    segments = len(points)

    for i in range(segments):
        next_i = (i + 1) % segments

        glBegin(GL_TRIANGLE_STRIP)

        for j in range(segments + 1):
            current_j = j % segments

            glColor3f(*torus_colors[i][current_j])
            glVertex3f(*points[i][current_j])

            glColor3f(*torus_colors[next_i][current_j])
            glVertex3f(*points[next_i][current_j])

        glEnd()


def draw_chain():
    for k in range(5):
        glPushMatrix()

        x = (k - 2) * 1.4
        y = 0.3 * math.sin(k * math.pi / 2)

        glTranslatef(x, y, 0.0)

        if k % 2 == 1:
            glRotatef(90.0, 1.0, 0.0, 0.0)

        draw_torus(torus_points, torus_colors)

        glPopMatrix()

def render(time):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    axes()

    if TASK >= 2:
        angle = time * 180.0 / math.pi
        spin(angle)

    if TASK == 1:
        draw_points()
    elif TASK == 2:
        draw_lines()
    elif TASK == 3:
        draw_triangles()
    elif TASK == 4:
        draw_triangle_strips()
    elif TASK == 5:
        draw_chain()


def update_viewport(window, width, height):
    if width == 0 or height == 0:
        return

    side = min(width, height)

    glViewport(
        (width - side) // 2,
        (height - side) // 2,
        side,
        side,
    )

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    glOrtho(-7.5, 7.5, -7.5, 7.5, -7.5, 7.5)

    glMatrixMode(GL_MODELVIEW)


def main():

    if not glfw.init():
        raise RuntimeError("Nie udało się uruchomić GLFW")

    try:
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)

        window = glfw.create_window(
            800, 800, "OpenGL — Egg", None, None
        )

        if not window:
            raise RuntimeError("Nie udało się utworzyć okna OpenGL")

        glfw.make_context_current(window)
        glfw.swap_interval(1)

        glClearColor(0.0, 0.0, 0.0, 1.0)
        glEnable(GL_DEPTH_TEST)

        build_egg()
        global torus_points, torus_colors
        torus_points, torus_colors = build_torus()

        glfw.set_framebuffer_size_callback(
            window, update_viewport
        )

        update_viewport(
            window, *glfw.get_framebuffer_size(window)
        )

        glfw.set_time(0.0)

        while not glfw.window_should_close(window):
            if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
                glfw.set_window_should_close(window, True)
            render(glfw.get_time())

            glfw.swap_buffers(window)
            glfw.poll_events()

    finally:
        glfw.terminate()


if __name__ == "__main__":
    main()