#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#endif
#include <GLFW/glfw3.h>
#include <GL/glu.h>

#include <cmath>
#include <cstdio>
#include <vector>

static const double PI = 3.14159265358979323846;
static const int N = 40;

struct Vec3 { float x, y, z; };

static std::vector<Vec3> eggV, eggN;
static bool showNormals = true;
static bool fixNormals = true;
static bool leftPressed = false;
static double lastX = 0.0, lastY = 0.0;
static double theta = 0.0, phi = 0.0;

static void eggPoint(double u, double v, Vec3& P, Vec3& n) {
    const double u2 = u * u, u3 = u2 * u, u4 = u3 * u, u5 = u4 * u;
    const double c = std::cos(PI * v), s = std::sin(PI * v);

    const double p  = -90 * u5 + 225 * u4 - 270 * u3 + 180 * u2 - 45 * u;
    const double dp = -450 * u4 + 900 * u3 - 810 * u2 + 360 * u - 45;

    P.x = (float)(p * c);
    P.y = (float)(160 * u4 - 320 * u3 + 160 * u2 - 5);
    P.z = (float)(p * s);

    const double xu = dp * c;
    const double xv = -PI * p * s;
    const double yu = 640 * u3 - 960 * u2 + 320 * u;
    const double yv = 0.0;
    const double zu = dp * s;
    const double zv = PI * p * c;

    double nx = yu * zv - zu * yv;
    double ny = zu * xv - xu * zv;
    double nz = xu * yv - yu * xv;

    const double len = std::sqrt(nx * nx + ny * ny + nz * nz);
    if (len < 1e-6) {
        n = (u < 0.25 || u > 0.75) ? Vec3{0.f, -1.f, 0.f} : Vec3{0.f, 1.f, 0.f};
        return;
    }
    nx /= len; ny /= len; nz /= len;

    if (fixNormals && u > 0.5) { nx = -nx; ny = -ny; nz = -nz; }

    n = Vec3{(float)nx, (float)ny, (float)nz};
}

static void buildEgg() {
    eggV.assign((N + 1) * (N + 1), Vec3{0, 0, 0});
    eggN.assign((N + 1) * (N + 1), Vec3{0, 0, 0});
    for (int i = 0; i <= N; ++i)
        for (int j = 0; j <= N; ++j)
            eggPoint((double)i / N, (double)j / N, eggV[i * (N + 1) + j], eggN[i * (N + 1) + j]);
}

static void drawEgg() {
    auto emit = [](int k) {
        glNormal3f(eggN[k].x, eggN[k].y, eggN[k].z);
        glVertex3f(eggV[k].x, eggV[k].y, eggV[k].z);
    };
    glBegin(GL_TRIANGLES);
    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            const int a = i * (N + 1) + j;
            const int b = (i + 1) * (N + 1) + j;
            const int c = a + 1;
            const int d = b + 1;
            emit(a); emit(b); emit(c);
            emit(c); emit(b); emit(d);
        }
    }
    glEnd();
}

static void drawNormals() {
    glBegin(GL_LINES);
    for (size_t k = 0; k < eggV.size(); ++k) {
        glVertex3f(eggV[k].x, eggV[k].y, eggV[k].z);
        glVertex3f(eggV[k].x + eggN[k].x, eggV[k].y + eggN[k].y, eggV[k].z + eggN[k].z);
    }
    glEnd();
}

static void startup() {
    glClearColor(0.05f, 0.05f, 0.08f, 1.0f);
    glEnable(GL_DEPTH_TEST);

    const GLfloat mat_ambient[]  = {1.0f, 1.0f, 1.0f, 1.0f};
    const GLfloat mat_diffuse[]  = {1.0f, 1.0f, 1.0f, 1.0f};
    const GLfloat mat_specular[] = {1.0f, 1.0f, 1.0f, 1.0f};
    glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, mat_ambient);
    glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, mat_diffuse);
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, mat_specular);
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 20.0f);

    const GLfloat light_ambient[]  = {0.1f, 0.1f, 0.0f, 1.0f};
    const GLfloat light_diffuse[]  = {0.8f, 0.8f, 0.0f, 1.0f};
    const GLfloat light_specular[] = {1.0f, 1.0f, 1.0f, 1.0f};
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient);
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse);
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular);
    glLightf(GL_LIGHT0, GL_CONSTANT_ATTENUATION, 1.0f);
    glLightf(GL_LIGHT0, GL_LINEAR_ATTENUATION, 0.05f);
    glLightf(GL_LIGHT0, GL_QUADRATIC_ATTENUATION, 0.001f);

    glShadeModel(GL_SMOOTH);
    glEnable(GL_LIGHTING);
    glEnable(GL_LIGHT0);

    buildEgg();
}

static void render() {
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    glMatrixMode(GL_MODELVIEW);
    glLoadIdentity();
    gluLookAt(0.0, 0.0, 20.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0);

    const GLfloat light_position[] = {0.0f, 0.0f, 10.0f, 1.0f};
    glLightfv(GL_LIGHT0, GL_POSITION, light_position);

    glRotatef((GLfloat)phi, 1.0f, 0.0f, 0.0f);
    glRotatef((GLfloat)theta, 0.0f, 1.0f, 0.0f);

    drawEgg();

    if (showNormals) {
        glDisable(GL_LIGHTING);
        glColor3f(0.2f, 1.0f, 0.2f);
        drawNormals();
        glEnable(GL_LIGHTING);
    }

    glFlush();
}

static void framebufferSizeCallback(GLFWwindow*, int w, int h) {
    if (h == 0) h = 1;
    glViewport(0, 0, w, h);
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    gluPerspective(60.0, (double)w / (double)h, 0.1, 200.0);
    glMatrixMode(GL_MODELVIEW);
}

static void keyCallback(GLFWwindow* window, int key, int, int action, int) {
    if (action != GLFW_PRESS) return;
    if (key == GLFW_KEY_ESCAPE) glfwSetWindowShouldClose(window, GLFW_TRUE);
    if (key == GLFW_KEY_N) {
        showNormals = !showNormals;
        std::printf("Wektory normalne: %s\n", showNormals ? "ON" : "OFF");
    }
    if (key == GLFW_KEY_F) {
        fixNormals = !fixNormals;
        buildEgg();
        std::printf("Odwracanie drugiej polowki: %s\n", fixNormals ? "ON" : "OFF");
    }
}

static void mouseButtonCallback(GLFWwindow* window, int button, int action, int) {
    if (button == GLFW_MOUSE_BUTTON_LEFT) {
        leftPressed = (action == GLFW_PRESS);
        if (leftPressed) glfwGetCursorPos(window, &lastX, &lastY);
    }
}

static void cursorPosCallback(GLFWwindow*, double x, double y) {
    if (leftPressed) {
        theta += (x - lastX) * 0.5;
        phi += (y - lastY) * 0.5;
    }
    lastX = x;
    lastY = y;
}

int main() {
    if (!glfwInit()) {
        std::fprintf(stderr, "Nie udalo sie zainicjalizowac GLFW\n");
        return 1;
    }

    GLFWwindow* window = glfwCreateWindow(900, 900, "GK Lab 5 - zadanie na 5.0", nullptr, nullptr);
    if (!window) {
        std::fprintf(stderr, "Nie udalo sie utworzyc okna\n");
        glfwTerminate();
        return 1;
    }
    glfwMakeContextCurrent(window);
    glfwSwapInterval(1);

    glfwSetFramebufferSizeCallback(window, framebufferSizeCallback);
    glfwSetKeyCallback(window, keyCallback);
    glfwSetMouseButtonCallback(window, mouseButtonCallback);
    glfwSetCursorPosCallback(window, cursorPosCallback);

    startup();

    int w, h;
    glfwGetFramebufferSize(window, &w, &h);
    framebufferSizeCallback(window, w, h);

    std::printf("LPM - obrot, N - normalne, F - odwracanie drugiej polowki, ESC - wyjscie\n");

    while (!glfwWindowShouldClose(window)) {
        render();
        glfwSwapBuffers(window);
        glfwPollEvents();
    }

    glfwDestroyWindow(window);
    glfwTerminate();
    return 0;
}
