#!/usr/bin/env python3
import sys
import math  

from glfw.GLFW import *

from OpenGL.GL import *
from OpenGL.GLU import *


viewer = [0.0, 0.0, 10.0]

theta = 90.0  
phi = 0.0 
theta1 = 180.0 
phi1 = 30.0  
R = 6.0  
pix2angle = 1.0

left_mouse_button_pressed = 0
right_mouse_button_pressed = 0
mouse_x_pos_old = 0
mouse_y_pos_old = 0
delta_x = 0
delta_y = 0 

mat_ambient = [1.0, 1.0, 1.0, 1.0]
mat_diffuse = [1.0, 1.0, 1.0, 1.0]
mat_specular = [1.0, 1.0, 1.0, 1.0]
mat_shininess = 20.0

light_ambient = [0.1, 0.1, 0.0, 1.0]
light_diffuse = [0.8, 0.8, 0.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_position = [0.0, 0.0, 10.0, 1.0]

light1_ambient = [0.0, 0.0, 0.1, 1.0] 
light1_diffuse = [0.0, 0.3, 0.8, 1.0]  
light1_specular = [1.0, 1.0, 1.0, 1.0] 
light1_position = [-10.0, 5.0, 0.0, 1.0]  

att_constant = 1.0
att_linear = 0.05
att_quadratic = 0.001

components = [ 
    ("ambient R", light_ambient, 0), ("ambient G", light_ambient, 1), ("ambient B", light_ambient, 2),  
    ("diffuse R", light_diffuse, 0), ("diffuse G", light_diffuse, 1), ("diffuse B", light_diffuse, 2),  
    ("specular R", light_specular, 0), ("specular G", light_specular, 1), ("specular B", light_specular, 2),  
]  
selected_component = 0  


def startup():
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

    glLightfv(GL_LIGHT1, GL_AMBIENT, light1_ambient) 
    glLightfv(GL_LIGHT1, GL_DIFFUSE, light1_diffuse)  
    glLightfv(GL_LIGHT1, GL_SPECULAR, light1_specular) 
    glLightfv(GL_LIGHT1, GL_POSITION, light1_position)

    glLightf(GL_LIGHT1, GL_CONSTANT_ATTENUATION, att_constant)  
    glLightf(GL_LIGHT1, GL_LINEAR_ATTENUATION, att_linear)  
    glLightf(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, att_quadratic) 

    glShadeModel(GL_SMOOTH)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1) 


def shutdown():
    pass


def spherical_to_xyz(theta_deg, phi_deg):  
    t = theta_deg * math.pi / 180.0 
    p = phi_deg * math.pi / 180.0 
    x_s = R * math.cos(t) * math.cos(p)  
    y_s = R * math.sin(p)  
    z_s = R * math.sin(t) * math.cos(p)  
    return x_s, y_s, z_s  


def draw_light_marker(x_s, y_s, z_s, color):
    glDisable(GL_LIGHTING)  
    glColor3f(color[0], color[1], color[2])  

    glTranslatef(x_s, y_s, z_s)  
    quadric = gluNewQuadric()  
    gluQuadricDrawStyle(quadric, GLU_LINE)  
    gluSphere(quadric, 0.5, 6, 5)  
    gluDeleteQuadric(quadric) 
    glTranslatef(-x_s, -y_s, -z_s)

    glEnable(GL_LIGHTING) 


def render(time):
    global theta, phi, theta1, phi1, delta_x, delta_y  

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    gluLookAt(viewer[0], viewer[1], viewer[2],
              0.0, 0.0, 0.0, 0.0, 1.0, 0.0)

    if left_mouse_button_pressed:
        theta += delta_x * pix2angle
        phi -= delta_y * pix2angle 

    if right_mouse_button_pressed:  
        theta1 += delta_x * pix2angle  
        phi1 -= delta_y * pix2angle 

    delta_x = 0 
    delta_y = 0  

    theta %= 360.0  
    phi %= 360.0  
    theta1 %= 360.0  
    phi1 %= 360.0  

    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)  
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse) 
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)  

    x0, y0, z0 = spherical_to_xyz(theta, phi)  
    x1, y1, z1 = spherical_to_xyz(theta1, phi1) 
    glLightfv(GL_LIGHT0, GL_POSITION, [x0, y0, z0, 1.0]) 
    glLightfv(GL_LIGHT1, GL_POSITION, [x1, y1, z1, 1.0])  

    draw_light_marker(x0, y0, z0, light_diffuse)  
    draw_light_marker(x1, y1, z1, light1_diffuse)  

    quadric = gluNewQuadric()
    gluQuadricDrawStyle(quadric, GLU_FILL)
    gluSphere(quadric, 3.0, 10, 10)
    gluDeleteQuadric(quadric)

    glFlush()


def update_viewport(window, width, height):
    global pix2angle
    pix2angle = 360.0 / width

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(70, 1.0, 0.1, 300.0)

    if width <= height:
        glViewport(0, int((height - width) / 2), width, width)
    else:
        glViewport(int((width - height) / 2), 0, height, height)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def print_selected(): 
    name, array, index = components[selected_component]  
    print(f"Wybrano: {name} = {array[index]:.1f}   |   "  
          f"ambient={light_ambient[:3]} diffuse={light_diffuse[:3]} specular={light_specular[:3]}")  


def keyboard_key_callback(window, key, scancode, action, mods):
    global selected_component 

    if key == GLFW_KEY_ESCAPE and action == GLFW_PRESS:
        glfwSetWindowShouldClose(window, GLFW_TRUE)

    if key == GLFW_KEY_SPACE and action == GLFW_PRESS: 
        selected_component = (selected_component + 1) % len(components) 
        print_selected()  

    if key in (GLFW_KEY_UP, GLFW_KEY_DOWN) and action in (GLFW_PRESS, GLFW_REPEAT):  
        name, array, index = components[selected_component]  
        step = 0.1 if key == GLFW_KEY_UP else -0.1 
        array[index] = round(max(0.0, min(1.0, array[index] + step)), 1) 
        print_selected() 


def mouse_motion_callback(window, x_pos, y_pos):
    global delta_x, delta_y
    global mouse_x_pos_old, mouse_y_pos_old  

    delta_x = x_pos - mouse_x_pos_old
    mouse_x_pos_old = x_pos

    delta_y = y_pos - mouse_y_pos_old  
    mouse_y_pos_old = y_pos  


def mouse_button_callback(window, button, action, mods):
    global left_mouse_button_pressed, right_mouse_button_pressed  

    if button == GLFW_MOUSE_BUTTON_LEFT:  
        if action == GLFW_PRESS:  
            left_mouse_button_pressed = 1  
        else:  
            left_mouse_button_pressed = 0  

    if button == GLFW_MOUSE_BUTTON_RIGHT:  
        if action == GLFW_PRESS: 
            right_mouse_button_pressed = 1  
        else:  
            right_mouse_button_pressed = 0  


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

    print("LPM - ruch światła 0 (żółte), PPM - ruch światła 1 (niebieskie)")  
    print("SPACJA - wybór składowej koloru światła 0, strzałki GÓRA/DÓŁ - zmiana o 0.1, ESC - wyjście") 
    print_selected() 

    startup()
    while not glfwWindowShouldClose(window):
        render(glfwGetTime())
        glfwSwapBuffers(window)
        glfwPollEvents()
    shutdown()

    glfwTerminate()


if __name__ == '__main__':
    main()