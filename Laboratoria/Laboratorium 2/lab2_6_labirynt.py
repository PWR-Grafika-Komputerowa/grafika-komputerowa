import sys
import random
from collections import deque

from glfw.GLFW import *
from OpenGL.GL import *

size = 20
show_solution = False
seed = 0
display_list = None
dirty = True


def generate_maze(n, rnd):
    right = [[True] * n for _ in range(n)]
    down = [[True] * n for _ in range(n)]
    visited = [[False] * n for _ in range(n)]

    stack = [(0, 0)]
    visited[0][0] = True
    while stack:
        r, c = stack[-1]
        neighbours = [(r + dr, c + dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                      if 0 <= r + dr < n and 0 <= c + dc < n and not visited[r + dr][c + dc]]
        if not neighbours:
            stack.pop()
            continue
        nr, nc = rnd.choice(neighbours)
        if nr == r:
            right[r][min(c, nc)] = False
        else:
            down[min(r, nr)][c] = False
        visited[nr][nc] = True
        stack.append((nr, nc))
    return right, down


def solve(n, right, down):
    start, goal = (0, 0), (n - 1, n - 1)
    prev = {start: None}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            break
        moves = []
        if c + 1 < n and not right[r][c]:
            moves.append((r, c + 1))
        if c - 1 >= 0 and not right[r][c - 1]:
            moves.append((r, c - 1))
        if r + 1 < n and not down[r][c]:
            moves.append((r + 1, c))
        if r - 1 >= 0 and not down[r - 1][c]:
            moves.append((r - 1, c))
        for m in moves:
            if m not in prev:
                prev[m] = (r, c)
                q.append(m)
    path, cur = [], goal
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    return path[::-1]


def build_display_list():
    global display_list
    rnd = random.Random(seed)
    right, down = generate_maze(size, rnd)

    cell = 180.0 / size
    x0, y0 = -90.0, 90.0

    def X(c):
        return x0 + c * cell

    def Y(r):
        return y0 - r * cell

    if display_list is None:
        display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)

    glBegin(GL_TRIANGLES)
    for (x, y, col) in [(-90, 90, (0.95, 0.9, 0.75)), (90, 90, (0.8, 0.9, 0.95)), (90, -90, (0.95, 0.8, 0.85)),
                        (-90, 90, (0.95, 0.9, 0.75)), (90, -90, (0.95, 0.8, 0.85)), (-90, -90, (0.85, 0.95, 0.8))]:
        glColor3fv(col)
        glVertex2f(x, y)
    glEnd()

    if show_solution:
        glColor3f(0.9, 0.2, 0.2)
        glLineWidth(3.0)
        glBegin(GL_LINE_STRIP)
        for (r, c) in solve(size, right, down):
            glVertex2f(X(c) + cell / 2, Y(r) - cell / 2)
        glEnd()

    glColor3f(0.1, 0.1, 0.2)
    glLineWidth(2.0)
    glBegin(GL_LINES)
    glVertex2f(X(1), Y(0)); glVertex2f(X(size), Y(0))
    glVertex2f(X(0), Y(0)); glVertex2f(X(0), Y(size))
    for r in range(size):
        for c in range(size):
            if right[r][c]:
                glVertex2f(X(c + 1), Y(r)); glVertex2f(X(c + 1), Y(r + 1))
            if down[r][c] and not (r == size - 1 and c == size - 1):
                glVertex2f(X(c), Y(r + 1)); glVertex2f(X(c + 1), Y(r + 1))
    glEnd()
    glLineWidth(1.0)
    glEndList()
    print(f"labirynt {size}x{size}, ziarno={seed}")


def startup():
    update_viewport(None, 600, 600)
    glClearColor(1.0, 1.0, 1.0, 1.0)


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
    global size, show_solution, seed, dirty
    if action != GLFW_PRESS:
        return
    if key == GLFW_KEY_ESCAPE:
        glfwSetWindowShouldClose(window, GLFW_TRUE)
        return
    if key == GLFW_KEY_SPACE:
        seed += 1
    elif key == GLFW_KEY_UP:
        size = min(size + 5, 60)
    elif key == GLFW_KEY_DOWN:
        size = max(size - 5, 5)
    elif key == GLFW_KEY_S:
        show_solution = not show_solution
    else:
        return
    dirty = True


def main():
    if not glfwInit():
        sys.exit(-1)
    window = glfwCreateWindow(600, 600, "Zadanie 2.6 - labirynt", None, None)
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
