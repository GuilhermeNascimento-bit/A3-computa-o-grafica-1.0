"""
Utils - Funções utilitárias
"""
from OpenGL.GL import *

def compile_shader(source, shader_type):
    """Compila um shader"""
    shader = glCreateShader(shader_type)
    glShaderSource(shader, source)
    glCompileShader(shader)

    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        print(f"Erro ao compilar shader: {glGetShaderInfoLog(shader)}")
        return None

    return shader

def create_shader_program(vert_source, frag_source):
    """Cria um programa de shader"""
    vert = compile_shader(vert_source, GL_VERTEX_SHADER)
    frag = compile_shader(frag_source, GL_FRAGMENT_SHADER)

    if not vert or not frag:
        return None

    program = glCreateProgram()
    glAttachShader(program, vert)
    glAttachShader(program, frag)
    glLinkProgram(program)

    if not glGetProgramiv(program, GL_LINK_STATUS):
        print(f"Erro ao linkar programa: {glGetProgramInfoLog(program)}")
        return None

    glDeleteShader(vert)
    glDeleteShader(frag)

    return program

def load_shader_from_file(vert_path, frag_path):
    """Carrega shaders de arquivos"""
    with open(vert_path, 'r') as f:
        vert_source = f.read()

    with open(frag_path, 'r') as f:
        frag_source = f.read()

    return create_shader_program(vert_source, frag_source)
