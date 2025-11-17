"""
Camera - Sistema de câmera FPS com pulo e gravidade
"""
import math
import numpy as np

class Camera:
    def __init__(self, pos=[0, 2, 5], yaw=-90, pitch=0):
        self.position = np.array(pos, dtype=np.float32)
        self.yaw = yaw  # Pode ser qualquer valor, sem limite!
        self.pitch = pitch
        self.front = np.array([0, 0, -1], dtype=np.float32)
        self.up = np.array([0, 1, 0], dtype=np.float32)
        self.right = np.array([1, 0, 0], dtype=np.float32)

        # Movimento
        self.velocity = np.array([0, 0, 0], dtype=np.float32)
        self.speed = 0.15
        self.sprint_multiplier = 2.0
        self.is_sprinting = False

        # Pulo e gravidade
        self.is_jumping = False
        self.jump_force = 0.5
        self.gravity = 0.015
        self.ground_level = 1.7  # Altura dos olhos

        # Mouse
        self.mouse_sensitivity = 0.1
        self.first_mouse = True
        self.last_x = 500
        self.last_y = 300

        self.update_vectors()

    def update_vectors(self):
        """Atualiza os vetores de direção da câmera"""
        # YAW e PITCH em radianos
        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        # Calcula o vetor front
        front_x = math.cos(yaw_rad) * math.cos(pitch_rad)
        front_y = math.sin(pitch_rad)
        front_z = math.sin(yaw_rad) * math.cos(pitch_rad)

        self.front = np.array([front_x, front_y, front_z], dtype=np.float32)
        self.front = self.front / np.linalg.norm(self.front)

        # Calcula vetor right
        self.right = np.cross(self.front, self.up)
        self.right = self.right / np.linalg.norm(self.right)

    def process_mouse(self, xpos, ypos):
        """Processa movimento do mouse"""
        if self.first_mouse:
            self.last_x = xpos
            self.last_y = ypos
            self.first_mouse = False
            return

        xoffset = xpos - self.last_x
        yoffset = self.last_y - ypos

        self.last_x = xpos
        self.last_y = ypos

        xoffset *= self.mouse_sensitivity
        yoffset *= self.mouse_sensitivity

        # YAW: SEM LIMITES! 360° completo!
        self.yaw += xoffset

        # PITCH: Limitado pra não virar de cabeça
        self.pitch += yoffset
        if self.pitch > 89.0:
            self.pitch = 89.0
        if self.pitch < -89.0:
            self.pitch = -89.0

        self.update_vectors()

    def process_movement(self, keys):
        """Processa teclas de movimento"""
        import pygame

        speed = self.speed
        if self.is_sprinting:
            speed *= self.sprint_multiplier

        # Movimento horizontal
        if keys[pygame.K_w]:
            self.position += self.front * speed
        if keys[pygame.K_s]:
            self.position -= self.front * speed
        if keys[pygame.K_a]:
            self.position -= self.right * speed
        if keys[pygame.K_d]:
            self.position += self.right * speed

        # Pulo
        if keys[pygame.K_SPACE] and not self.is_jumping:
            self.is_jumping = True
            self.velocity[1] = self.jump_force

        # Sprint
        self.is_sprinting = keys[pygame.K_LSHIFT]

    def update(self, terrain_height=0):
        """Atualiza posição (gravidade, pulo)"""
        # Gravidade
        self.velocity[1] -= self.gravity
        self.position += self.velocity

        # Colisão com chão
        if self.position[1] <= self.ground_level + terrain_height:
            self.position[1] = self.ground_level + terrain_height
            self.velocity[1] = 0
            self.is_jumping = False
