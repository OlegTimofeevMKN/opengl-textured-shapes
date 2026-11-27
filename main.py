import math
import sys

import pygame
from pygame.locals import *

from OpenGL.GL import *
from OpenGL.GLU import *

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

ROTATION_X = 0
ROTATION_Y = 0

TEXTURE_SIZE = 256

def create_texture():
    """Создание шахматной текстуры."""
    surface = pygame.Surface((TEXTURE_SIZE, TEXTURE_SIZE))

    cell_size = 32

    for y in range(0, TEXTURE_SIZE, cell_size):
        for x in range(0, TEXTURE_SIZE, cell_size):
            if (x // cell_size + y // cell_size) % 2 == 0:
                color = (40, 160, 220)
            else:
                color = (240, 190, 60)

            pygame.draw.rect(
                surface,
                color,
                (x, y, cell_size, cell_size)
            )

    texture_data = pygame.image.tostring(surface, "RGB", True)

    texture_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture_id)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    glTexImage2D(
        GL_TEXTURE_2D,
        0,
        GL_RGB,
        TEXTURE_SIZE,
        TEXTURE_SIZE,
        0,
        GL_RGB,
        GL_UNSIGNED_BYTE,
        texture_data
    )

    return texture_id

def draw_cylinder():
    """Отрисовка цилиндра с текстурой."""
    quadric = gluNewQuadric()

    gluQuadricTexture(quadric, GL_TRUE)

    gluCylinder(
        quadric,
        1.0,
        1.0,
        2.0,
        48,
        24
    )

    gluDisk(quadric, 0, 1.0, 48, 1)

    glPushMatrix()
    glTranslatef(0, 0, 2.0)
    gluDisk(quadric, 0, 1.0, 48, 1)
    glPopMatrix()

    gluDeleteQuadric(quadric)

def draw_cone():
    """Отрисовка конуса с текстурой."""
    quadric = gluNewQuadric()

    gluQuadricTexture(quadric, GL_TRUE)

    gluCylinder(
        quadric,
        1.0,
        0.0,
        2.0,
        48,
        24
    )

    gluDisk(quadric, 0, 1.0, 48, 1)

    gluDeleteQuadric(quadric)

def draw_disk():
    """Отрисовка полного диска с текстурой."""
    quadric = gluNewQuadric()

    gluQuadricTexture(quadric, GL_TRUE)

    gluDisk(
        quadric,
        0,
        1.2,
        64,
        8
    )

    gluDeleteQuadric(quadric)

def draw_partial_disk():
    """Отрисовка частичного диска с текстурой."""
    quadric = gluNewQuadric()

    gluQuadricTexture(quadric, GL_TRUE)

    gluPartialDisk(
        quadric,
        0.2,
        1.2,
        64,
        8,
        0,
        240
    )

    gluDeleteQuadric(quadric)

def draw_text(text, x, y, font):
    """Вывод текста в окне."""
    surface = font.render(text, True, (255, 255, 255))

    text_data = pygame.image.tostring(surface, "RGBA", True)

    glWindowPos2d(x, y)

    glDrawPixels(
        surface.get_width(),
        surface.get_height(),
        GL_RGBA,
        GL_UNSIGNED_BYTE,
        text_data
    )

def main():
    global ROTATION_X, ROTATION_Y

    pygame.init()

    pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        DOUBLEBUF | OPENGL
    )

    pygame.display.set_caption("OpenGL - Textured Shapes")

    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(
        45,
        WINDOW_WIDTH / WINDOW_HEIGHT,
        0.1,
        50.0
    )

    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_TEXTURE_2D)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    texture_id = create_texture()

    font = pygame.font.SysFont("Arial", 24)

    shapes = [
        ("Цилиндр", draw_cylinder),
        ("Конус", draw_cone),
        ("Диск", draw_disk),
        ("Частичный диск", draw_partial_disk)
    ]

    current_shape = 0

    clock = pygame.time.Clock()

    mouse_pressed = False
    last_mouse_position = None

    running = True

    while running:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif pygame.K_1 <= event.key <= pygame.K_4:
                    current_shape = event.key - pygame.K_1

                elif event.key == pygame.K_r:
                    ROTATION_X = 0
                    ROTATION_Y = 0

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pressed = True
                    last_mouse_position = event.pos

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_pressed = False
                    last_mouse_position = None

            elif event.type == pygame.MOUSEMOTION and mouse_pressed:
                if last_mouse_position is not None:
                    dx = event.pos[0] - last_mouse_position[0]
                    dy = event.pos[1] - last_mouse_position[1]

                    ROTATION_Y += dx * 0.5
                    ROTATION_X += dy * 0.5

                    last_mouse_position = event.pos

        glClearColor(0.08, 0.09, 0.14, 1.0)

        glClear(
            GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT
        )

        glLoadIdentity()

        glTranslatef(0, 0, -6)

        glRotatef(ROTATION_X, 1, 0, 0)
        glRotatef(ROTATION_Y, 0, 1, 0)

        glBindTexture(GL_TEXTURE_2D, texture_id)

        shapes[current_shape][1]()

        glDisable(GL_TEXTURE_2D)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()

        glOrtho(
            0,
            WINDOW_WIDTH,
            0,
            WINDOW_HEIGHT,
            -1,
            1
        )

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)

        draw_text(
            "OpenGL: " + shapes[current_shape][0],
            20,
            WINDOW_HEIGHT - 40,
            font
        )

        draw_text(
            "1-4: Выбор фигуры | Мышь: Вращение | R: Сброс | Esc: Выход",
            20,
            20,
            font
        )

        glEnable(GL_DEPTH_TEST)

        glPopMatrix()

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()

        glMatrixMode(GL_MODELVIEW)

        glEnable(GL_TEXTURE_2D)

        pygame.display.flip()

        clock.tick(60)

    glDeleteTextures([texture_id])

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main() 