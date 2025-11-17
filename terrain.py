"""
Terrain - Geração procedural de terreno com Perlin Noise (implementado internamente)
"""
import numpy as np
from OpenGL.GL import *
import ctypes
import random
import math

# ===== PERLIN NOISE (Implementado internamente) =====
class PerlinNoise:
    """Perlin Noise simplificado e CORRIGIDO"""

    def __init__(self, seed=None):
        if seed is not None:
            random.seed(seed)

        self.p = list(range(256))
        random.shuffle(self.p)
        self.p = self.p + self.p

    def _fade(self, t):
        """Smoothstep function"""
        return t * t * t * (t * (t * 6 - 15) + 10)

    def _lerp(self, t, a, b):
        """Linear interpolation"""
        return a + t * (b - a)

    def _grad(self, hash_val, x, y, z=0):
        """Gradient function - CORRIGIDO"""
        h = hash_val & 15

        if h < 8:
            u = x
        else:
            u = y

        if h < 4:
            v = y
        elif h == 12 or h == 14:
            v = x
        else:
            v = z

        if (h & 1) == 0:
            result1 = u
        else:
            result1 = -u

        if (h & 2) == 0:
            result2 = v
        else:
            result2 = -v

        return result1 + result2

    def noise(self, x, y, z=0):
        """Perlin noise function - 2D ou 3D"""

        xi = int(x) & 255
        yi = int(y) & 255
        zi = int(z) & 255

        xf = x - int(x)
        yf = y - int(y)
        zf = z - int(z)

        u = self._fade(xf)
        v = self._fade(yf)
        w = self._fade(zf)

        p = self.p

        aaa = p[p[p[xi] + yi] + zi]
        aab = p[p[p[xi] + yi] + zi + 1]
        aba = p[p[p[xi] + yi + 1] + zi]
        abb = p[p[p[xi] + yi + 1] + zi + 1]
        baa = p[p[p[xi + 1] + yi] + zi]
        bab = p[p[p[xi + 1] + yi] + zi + 1]
        bba = p[p[p[xi + 1] + yi + 1] + zi]
        bbb = p[p[p[xi + 1] + yi + 1] + zi + 1]

        ga000 = self._grad(aaa, xf, yf, zf)
        ga100 = self._grad(baa, xf - 1, yf, zf)
        ga010 = self._grad(aba, xf, yf - 1, zf)
        ga110 = self._grad(bba, xf - 1, yf - 1, zf)
        ga001 = self._grad(aab, xf, yf, zf - 1)
        ga101 = self._grad(bab, xf - 1, yf, zf - 1)
        ga011 = self._grad(abb, xf, yf - 1, zf - 1)
        ga111 = self._grad(bbb, xf - 1, yf - 1, zf - 1)

        ga00 = self._lerp(u, ga000, ga100)
        ga10 = self._lerp(u, ga010, ga110)
        ga0 = self._lerp(v, ga00, ga10)

        ga01 = self._lerp(u, ga001, ga101)
        ga11 = self._lerp(u, ga011, ga111)
        ga1 = self._lerp(v, ga01, ga11)

        result = self._lerp(w, ga0, ga1)

        return (result + 1) / 2


def pnoise2(x, y, octaves=1, persistence=0.5, lacunarity=2.0, seed=None):
    """Generate 2D Perlin noise with fractional Brownian Motion"""
    if seed is None:
        seed = random.randint(0, 65535)

    noise_gen = PerlinNoise(seed)

    amplitude = 1.0
    frequency = 1.0
    max_amplitude = 0.0
    value = 0.0

    for _ in range(octaves):
        value += noise_gen.noise(x * frequency, y * frequency) * amplitude
        max_amplitude += amplitude
        amplitude *= persistence
        frequency *= lacunarity

    return (value / max_amplitude if max_amplitude > 0 else 0) * 2 - 1


# ===== TERRAIN CLASS =====
class Terrain:
    def __init__(self, width=300, height=300, scale=2.0):
        self.width = width
        self.height = height
        self.scale = scale
        self.vertices = []
        self.indices = []
        self.normals = []
        self.vao = None
        self.vbo = None
        self.ebo = None
        self.vertex_count = 0

        # Base (plano verde embaixo COM TEXTURA MELHOR)
        self.base_vao = None
        self.base_vbo = None
        self.base_ebo = None
        self.base_vertex_count = 0

        print("[Terrain] Iniciando geração de terreno...")
        self.generate()
        self.create_base_with_texture()
        print("[Terrain] Terreno gerado com sucesso!")

    def generate(self):
        """Gera o terreno usando Perlin Noise - ALTURA NORMAL"""
        size = 100

        print(f"[Terrain] Gerando altura com Perlin Noise (tamanho: {size}x{size})...")

        # Gera altura usando Perlin Noise
        heights = np.zeros((size, size))
        for x in range(size):
            for z in range(size):
                heights[x, z] = pnoise2(
                    x / 10.0, z / 10.0,
                    octaves=4, persistence=0.5, lacunarity=2.0
                ) * 3.0

        print("[Terrain] Criando vértices...")

        # Cria vértices
        self.vertices = []
        for x in range(size):
            for z in range(size):
                px = (x / (size - 1)) * self.width - self.width / 2
                pz = (z / (size - 1)) * self.height - self.height / 2
                py = heights[x, z]
                self.vertices.append([px, py, pz])

        print("[Terrain] Criando índices...")

        # Cria índices (triângulos)
        self.indices = []
        for x in range(size - 1):
            for z in range(size - 1):
                a = x * size + z
                b = a + 1
                c = a + size
                d = c + 1

                self.indices.extend([a, c, b])
                self.indices.extend([b, c, d])

        self.vertices = np.array(self.vertices, dtype=np.float32)
        self.indices = np.array(self.indices, dtype=np.uint32)

        print("[Terrain] Calculando normais...")

        # Calcula normais
        self.compute_normals()

        print("[Terrain] Configurando malha OpenGL...")

        # Setup OpenGL
        self.setup_mesh()

    def create_base_with_texture(self):
        """Cria um plano verde gigante embaixo com MUITA TEXTURA"""
        print("[Terrain] Criando base verde com MUITA TEXTURA...")

        # Plano verde embaixo (bem baixo, Y = -10)
        base_size = 400
        base_y = -10
        base_resolution = 150  # MUITO MAIOR! (era 50)

        base_vertices = []

        # Gera vértices com padrão de Perlin Noise na base
        for x in range(base_resolution):
            for z in range(base_resolution):
                # Posição no espaço
                px = (x / (base_resolution - 1)) * base_size * 2 - base_size
                pz = (z / (base_resolution - 1)) * base_size * 2 - base_size

                # Padrão de Perlin Noise MAIOR (mais visível)
                noise_val = pnoise2(
                    x / 5.0, z / 5.0,  # Escala maior (era 10)
                    octaves=4, persistence=0.5, lacunarity=2.0
                ) * 1.0  # MUITO MAIOR (era 0.2)

                py = base_y + noise_val
                base_vertices.append([px, py, pz])

        # Cria índices para a base
        base_indices = []
        for x in range(base_resolution - 1):
            for z in range(base_resolution - 1):
                a = x * base_resolution + z
                b = a + 1
                c = a + base_resolution
                d = c + 1

                base_indices.extend([a, c, b])
                base_indices.extend([b, c, d])

        base_vertices = np.array(base_vertices, dtype=np.float32)
        base_indices = np.array(base_indices, dtype=np.uint32)

        # Calcula normais da base
        base_normals = np.zeros_like(base_vertices)

        for i in range(0, len(base_indices), 3):
            a = base_indices[i]
            b = base_indices[i + 1]
            c = base_indices[i + 2]

            v1 = base_vertices[b] - base_vertices[a]
            v2 = base_vertices[c] - base_vertices[a]

            normal = np.cross(v1, v2)
            n_len = np.linalg.norm(normal)
            if n_len > 0:
                normal = normal / n_len

            base_normals[a] += normal
            base_normals[b] += normal
            base_normals[c] += normal

        for i in range(len(base_normals)):
            n_len = np.linalg.norm(base_normals[i])
            if n_len > 0:
                base_normals[i] = base_normals[i] / n_len

        # Setup VAO/VBO
        self.base_vao = glGenVertexArrays(1)
        self.base_vbo = glGenBuffers(1)
        self.base_ebo = glGenBuffers(1)

        glBindVertexArray(self.base_vao)

        # VBO
        data = np.hstack([base_vertices, base_normals]).astype(np.float32)
        glBindBuffer(GL_ARRAY_BUFFER, self.base_vbo)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

        # EBO
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.base_ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, base_indices.nbytes, base_indices, GL_STATIC_DRAW)

        # Atributos
        stride = 24
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

        self.base_vertex_count = len(base_indices)

    def compute_normals(self):
        """Calcula as normais dos vértices"""
        self.normals = np.zeros_like(self.vertices)

        for i in range(0, len(self.indices), 3):
            a = self.indices[i]
            b = self.indices[i + 1]
            c = self.indices[i + 2]

            v1 = self.vertices[b] - self.vertices[a]
            v2 = self.vertices[c] - self.vertices[a]

            normal = np.cross(v1, v2)
            n_len = np.linalg.norm(normal)
            if n_len > 0:
                normal = normal / n_len

            self.normals[a] += normal
            self.normals[b] += normal
            self.normals[c] += normal

        for i in range(len(self.normals)):
            n_len = np.linalg.norm(self.normals[i])
            if n_len > 0:
                self.normals[i] = self.normals[i] / n_len

    def setup_mesh(self):
        """Configura VAO, VBO e EBO"""
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)

        glBindVertexArray(self.vao)

        # VBO - Vértices e normais
        data = np.hstack([self.vertices, self.normals]).astype(np.float32)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

        # EBO - Índices
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)

        # Atributos
        stride = 24

        # Posição
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))

        # Normal
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)

        self.vertex_count = len(self.indices)

    def render(self):
        """Renderiza o terreno e a base"""
        # Renderiza base (plano verde embaixo COM MUITA TEXTURA)
        glBindVertexArray(self.base_vao)
        glDrawElements(GL_TRIANGLES, self.base_vertex_count, GL_UNSIGNED_INT, None)

        # Renderiza terreno
        glBindVertexArray(self.vao)
        glDrawElements(GL_TRIANGLES, self.vertex_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
