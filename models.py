"""
Models - Sistema para renderizar modelos (cubos como placeholder)
"""
import numpy as np
from OpenGL.GL import *
import random
import math

class Cube:
    def __init__(self, position, color, scale=1.0):
        self.position = np.array(position, dtype=np.float32)
        self.color = np.array(color, dtype=np.float32)
        self.scale = scale

        self.vertices = None
        self.indices = None
        self.vao = None
        self.vbo = None
        self.ebo = None

        self.create_cube()

    def create_cube(self):
        """Cria os dados de um cubo"""
        self.vertices = np.array([
            # Frente
            [-1, -1,  1],  [1, -1,  1],  [1,  1,  1],  [-1,  1,  1],
            # Trás
            [-1, -1, -1],  [-1,  1, -1],  [1,  1, -1],  [1, -1, -1],
            # Topo
            [-1,  1, -1],  [-1,  1,  1],  [1,  1,  1],  [1,  1, -1],
            # Base
            [-1, -1, -1],  [1, -1, -1],  [1, -1,  1],  [-1, -1,  1],
            # Direita
            [1, -1, -1],  [1,  1, -1],  [1,  1,  1],  [1, -1,  1],
            # Esquerda
            [-1, -1, -1],  [-1, -1,  1],  [-1,  1,  1],  [-1,  1, -1],
        ], dtype=np.float32) * self.scale

        self.indices = np.array([
            0, 1, 2,  2, 3, 0,    # Frente
            4, 5, 6,  6, 7, 4,    # Trás
            8, 9, 10,  10, 11, 8,  # Topo
            12, 13, 14,  14, 15, 12,  # Base
            16, 17, 18,  18, 19, 16,  # Direita
            20, 21, 22,  22, 23, 20,  # Esquerda
        ], dtype=np.uint32)

        self.setup_mesh()

    def setup_mesh(self):
        """Configura VAO e VBO"""
        import ctypes

        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)

        glBindVertexArray(self.vao)

        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, self.vertices.nbytes, self.vertices, GL_STATIC_DRAW)

        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)

        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 12, ctypes.c_void_p(0))

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

    def render(self, shader_program):
        """Renderiza o cubo"""
        import ctypes

        # Cria matriz modelo manualmente (sem pyrr)
        model = np.eye(4, dtype=np.float32)
        model[0, 3] = self.position[0]
        model[1, 3] = self.position[1]
        model[2, 3] = self.position[2]
        model[0:3, 0:3] *= self.scale

        # Passa uniforms
        loc = glGetUniformLocation(shader_program, "model")
        glUniformMatrix4fv(loc, 1, GL_TRUE, model)

        loc = glGetUniformLocation(shader_program, "objectColor")
        glUniform3f(loc, self.color[0], self.color[1], self.color[2])

        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, len(self.indices), GL_UNSIGNED_INT, None)
        glBindVertexArray(0)


class CubeInstancer:
    """Renderiza múltiplos cubos eficientemente"""
    def __init__(self, count=80):
        self.count = count
        self.cubes = []
        self.positions = []
        self.colors = []

    def add_cube(self, position, color):
        """Adiciona um cubo à lista"""
        self.cubes.append(Cube(position, color, scale=0.5))
        self.positions.append(position)
        self.colors.append(color)

    def generate_random_cubes(self, terrain_width=300, types=4):
        """Gera cubos aleatórios espalhados pelo terreno"""
        color_map = [
            (1.0, 0.0, 0.0),    # Vermelho
            (0.0, 0.0, 1.0),    # Azul
            (1.0, 1.0, 0.0),    # Amarelo
            (1.0, 0.0, 1.0),    # Magenta
        ]

        cubes_per_type = 20
        for cube_type in range(types):
            color = color_map[cube_type]
            for _ in range(cubes_per_type):
                x = random.uniform(-terrain_width/2, terrain_width/2)
                z = random.uniform(-terrain_width/2, terrain_width/2)
                y = 1.0
                self.add_cube([x, y, z], color)

    def render_all(self, shader_program):
        """Renderiza todos os cubos"""
        for cube in self.cubes:
            cube.render(shader_program)
