#!/usr/bin/env python3
"""
Projeto OpenGL Avançado - Cenário Virtual
Terreno procedural + Cubos + Ciclo dia/noite + Câmera FPS

Controles:
    W/A/S/D - Movimentação
    Mouse   - Olhar ao redor
    Space   - Pular
    Shift   - Correr
    ESC     - Sair
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import sys
import time

# Importar módulos locais
from camera import Camera
from terrain import Terrain
from lighting import DayNightCycle
from models import CubeInstancer
from utils import create_shader_program

# ==================== CONFIG ====================
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
FOG_DENSITY = 0.005
# ===============================================

def create_look_at(eye, target, up):
    """Cria uma matriz LookAt (sem pyrr)"""
    f = np.array(target) - np.array(eye)
    f = f / np.linalg.norm(f)

    s = np.cross(f, np.array(up))
    s = s / np.linalg.norm(s)

    u = np.cross(s, f)

    result = np.eye(4, dtype=np.float32)
    result[0, 0:3] = s
    result[1, 0:3] = u
    result[2, 0:3] = -f
    result[0, 3] = -np.dot(s, eye)
    result[1, 3] = -np.dot(u, eye)
    result[2, 3] = np.dot(f, eye)

    return result

def main():
    pygame.init()

    # Criar janela OpenGL
    display = (WINDOW_WIDTH, WINDOW_HEIGHT)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("OpenGL - Cenário Virtual com Terreno e Cubos")

    # Configuração OpenGL
    # COR INICIAL: Verde (não azul!)
    glClearColor(0.3, 0.6, 0.2, 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)

    # Projeção
    glMatrixMode(GL_PROJECTION)
    gluPerspective(45, (display[0] / display[1]), 0.1, 500.0)
    glMatrixMode(GL_MODELVIEW)

    # Esconder mouse
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)

    print("\n[Main] Criando sistemas...")

    # Criar sistemas
    camera = Camera([0, 5, 20])
    terrain = Terrain(width=300, height=300)
    day_night = DayNightCycle()
    cube_instancer = CubeInstancer()
    cube_instancer.generate_random_cubes(terrain_width=300, types=4)

    print("[Main] Carregando shaders...")

    # Carregar shaders
    f = open('terrain.vert', 'r', encoding='utf-8')
    terrain_vert = f.read()
    f = open('terrain.frag', 'r', encoding='utf-8')
    terrain_frag = f.read()

    f = open('model.vert', 'r', encoding='utf-8')
    model_vert = f.read()
    f = open('model.frag', 'r', encoding='utf-8')
    model_frag = f.read()

    terrain_shader = create_shader_program(terrain_vert, terrain_frag)
    model_shader = create_shader_program(model_vert, model_frag)

    if not terrain_shader or not model_shader:
        print("[Main] Erro ao carregar shaders!")
        return

    print("[Main] Shaders carregados com sucesso!")

    # Loop principal
    clock = pygame.time.Clock()
    running = True

    print("\n" + "="*60)
    print("🎮 CONTROLES:")
    print("="*60)
    print("W/A/S/D  - Movimentação")
    print("Mouse    - Olhar ao redor")
    print("Space    - Pular")
    print("Shift    - Correr (2x velocidade)")
    print("ESC      - Sair")
    print("="*60 + "\n")

    last_time = time.time()
    frame_count = 0

    print("[Main] Loop principal iniciado!")

    while running:
        current_time = time.time()
        dt = current_time - last_time
        last_time = current_time

        # Eventos
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
            elif event.type == MOUSEMOTION:
                camera.process_mouse(event.pos[0], event.pos[1])

        # Input
        keys = pygame.key.get_pressed()
        camera.process_movement(keys)
        camera.update()

        # Atualizar ciclo dia/noite
        day_night.update(dt)

        # Limpar tela com cor VERDE (não azul!)
        # Cor verde base
        bg_color = np.array([0.3, 0.6, 0.2], dtype=np.float32)

        glClearColor(bg_color[0], bg_color[1], bg_color[2], 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Configurar câmera
        glLoadIdentity()

        # Criar matriz LookAt
        target = camera.position + camera.front
        view = create_look_at(camera.position, target, camera.up)
        glMultMatrixf(view.T)

        # ===== Renderizar Terreno =====
        glUseProgram(terrain_shader)

        # Uniforms do terreno
        loc = glGetUniformLocation(terrain_shader, "sunPos")
        glUniform3f(loc, day_night.sun_position[0], day_night.sun_position[1], 
                    day_night.sun_position[2])

        loc = glGetUniformLocation(terrain_shader, "sunColor")
        glUniform3f(loc, day_night.sun_color[0], day_night.sun_color[1], 
                    day_night.sun_color[2])

        loc = glGetUniformLocation(terrain_shader, "skyColor")
        # Sky color também VERDE!
        glUniform3f(loc, bg_color[0], bg_color[1], bg_color[2])

        loc = glGetUniformLocation(terrain_shader, "fogDensity")
        glUniform1f(loc, FOG_DENSITY)

        terrain.render()

        # ===== Renderizar Cubos =====
        glUseProgram(model_shader)

        # Uniforms dos cubos
        loc = glGetUniformLocation(model_shader, "sunPos")
        glUniform3f(loc, day_night.sun_position[0], day_night.sun_position[1], 
                    day_night.sun_position[2])

        loc = glGetUniformLocation(model_shader, "sunColor")
        glUniform3f(loc, day_night.sun_color[0], day_night.sun_color[1], 
                    day_night.sun_color[2])

        loc = glGetUniformLocation(model_shader, "skyColor")
        # Sky color também VERDE!
        glUniform3f(loc, bg_color[0], bg_color[1], bg_color[2])

        loc = glGetUniformLocation(model_shader, "fogDensity")
        glUniform1f(loc, FOG_DENSITY)

        cube_instancer.render_all(model_shader)

        # Swapbuffers
        pygame.display.flip()
        clock.tick(60)

        # Mostrar FPS e hora (a cada 3 segundos)
        frame_count += 1
        if frame_count % 180 == 0:
            fps = clock.get_fps()
            pygame.display.set_caption(
                f"OpenGL - Hora: {day_night.get_time_string()} | "
                f"FPS: {fps:.1f}"
            )

    pygame.quit()
    print("[Main] Programa finalizado!")

if __name__ == "__main__":
    main()
