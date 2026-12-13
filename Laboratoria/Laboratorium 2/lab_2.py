import random
import glfw
from OpenGL.GL import *

TASK = 5
LEVEL = 3

def triangle():
    glBegin(GL_TRIANGLES)

    glColor3f(1.0, 0.0, 0.0)
    glVertex2f(-70.0, -60.0)

    glColor3f(0.0, 1.0, 0.0)
    glVertex2f(70.0, -60.0)

    glColor3f(0.0, 0.0, 1.0)
    glVertex2f(0.0, 70.0)

    glEnd()


def rectangle(x, y, a, b, d=0.0):
    vertices = [
        [x, y],
        [x + a, y],
        [x + a, y + b],
        [x, y + b],
    ]


    for vertex in vertices:
        vertex[0] += random.uniform(-d, d) * a
        vertex[1] += random.uniform(-d, d) * b

    colors = []

    for vertex in vertices:
        color = (
            random.random(),
            random.random(),
            random.random(),
        )
        colors.append(color)

    glBegin(GL_TRIANGLES)
    for index in (0, 1, 2, 0, 2, 3):
        glColor3f(*colors[index])
        glVertex2f(*vertices[index])
    glEnd()


def carpet_recursive(x, y, a, b, level):
    if level == 0:
        rectangle(x, y, a, b)
        return

    w = a / 3.0
    h = b / 3.0

    for row in range(3):
        for col in range(3):
            if row == 1 and col == 1:
                continue

            carpet_recursive(
                x + col * w,
                y + row * h,
                w,
                h,
                level - 1,
            )


def sierpinski_triangle(a, b, c, level):
    if level == 0:
        glBegin(GL_TRIANGLES)

        for x, y in (a, b, c):
            glColor3f(
                random.random(),
                random.random(),
                random.random(),
            )
            glVertex2f(x, y)

        glEnd()
        return

    ab = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    bc = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
    ca = ((c[0] + a[0]) / 2, (c[1] + a[1]) / 2)

    sierpinski_triangle(a, ab, ca, level - 1)
    sierpinski_triangle(ab, b, bc, level - 1)
    sierpinski_triangle(ca, bc, c, level - 1)
def render():
    glClear(GL_COLOR_BUFFER_BIT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


    if TASK == 1:
        triangle()
    elif TASK == 2:
        rectangle(-60, -40, 120, 80)
    elif TASK == 3:
        rectangle(-60, -40, 120, 80, d=0.15)
    elif TASK == 4:
        carpet_recursive(-90, -70, 180, 140, LEVEL)
    elif TASK == 5:
        sierpinski_triangle(
            (-90.0, -77.94),
            (90.0, -77.94),
            (0.0, 77.94),
            LEVEL,
        )


def resize(window, width, height):

    side = min(width, height)
    glViewport((width - side) // 2, (height - side) // 2, side, side)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(-100, 100, -100, 100, -1, 1)

    glMatrixMode(GL_MODELVIEW)


def main():
    if not glfw.init():
        raise RuntimeError("Nie udało się uruchomić GLFW")

    try:
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 2)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)

        window = glfw.create_window(800, 800, "OpenGL Lab", None, None)
        if not window:
            raise RuntimeError("Nie udało się utworzyć okna OpenGL")

        glfw.make_context_current(window)
        glfw.swap_interval(1)

        glClearColor(1.0, 1.0, 1.0, 1.0)
        glfw.set_framebuffer_size_callback(window, resize)
        resize(window, *glfw.get_framebuffer_size(window))

        random.seed()
        scene_seed = random.randrange(2 ** 32)
        while not glfw.window_should_close(window):
            if glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS:
                glfw.set_window_should_close(window, True)
            random.seed(scene_seed)
            render()
            glfw.swap_buffers(window)
            glfw.poll_events()
    finally:
        glfw.terminate()


if __name__ == "__main__":
    main()