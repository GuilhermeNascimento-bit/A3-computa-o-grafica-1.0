# OpenGL Advanced - Virtual Scenario Project

Um projeto educacional de computação gráfica usando OpenGL, Python e Pygame. Apresenta um cenário virtual com terreno procedural, ciclo dia/noite dinâmico e câmera em primeira pessoa.

## 🎯 Funcionalidades Principais

### ✅ Terreno Procedural (300m × 300m)
- Gerado com Perlin Noise
- Malha otimizada com VAO/VBO
- Iluminação com cálculo de normais
- Efeito de neblina (fog)

### ✅ Cubos como Placeholders (80 unidades)
- 4 tipos diferentes (cores: vermelho, azul, amarelo, magenta)
- 20 cubos de cada tipo
- Posicionamento aleatório
- Prontos para substituição por modelos FBX

### ✅ Sistema de Iluminação Avançado
- Sol que se move de leste para oeste
- Ciclo dia/noite dinâmico (24 minutos = 1 dia)
- Cores de céu que mudam com a hora
- Cores de luz do sol que variam

### ✅ Câmera em Primeira Pessoa (FPS)
- Movimento WASD
- Rotação com mouse
- Pulo com gravidade
- Sprint (Shift)

### ✅ Efeitos Visuais
- Neblina exponencial
- Iluminação Lambertiana
- Renderização otimizada

---

## 🚀 Início Rápido

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Executar

```bash
python main.py
```

---

## 🎮 Controles

| Tecla | Ação |
|-------|------|
| **W** | Andar para frente |
| **A** | Andar para esquerda |
| **S** | Andar para trás |
| **D** | Andar para direita |
| **Mouse** | Olhar ao redor |
| **Space** | Pular |
| **Shift** | Sprint (2× velocidade) |
| **ESC** | Sair |

---

## 📁 Estrutura do Projeto

```
projeto-opengl/
├── main.py                 # Arquivo principal (execute aqui!)
├── requirements.txt        # Dependências
├── documentacao_projeto.pdf # Documentação completa
│
├── camera.py              # Sistema de câmera FPS
├── terrain.py             # Geração de terreno
├── lighting.py            # Ciclo dia/noite
├── models.py              # Cubos e modelos
├── utils.py               # Funções utilitárias
│
├── terrain.vert/frag      # Shaders do terreno
└── model.vert/frag        # Shaders dos modelos
```

---

## 🔧 Técnicas OpenGL Utilizadas

- **GLSL Shaders** (Vertex e Fragment)
- **VAO/VBO** para otimização
- **Iluminação Lambertiana**
- **Fog Exponencial**
- **Transformações 3D** (matrizes)
- **Câmera LookAt**

---

## 📊 Performance

- **FPS**: 60 (vsync)
- **Geometria**: ~10.000 triângulos (terreno) + 480 cubos
- **VRAM**: ~50-100MB
- **CPU**: Otimizado com culling

---

## 🎓 Para Fins Educacionais

Este projeto demonstra:
- ✅ Geração procedural com Perlin Noise
- ✅ Renderização com OpenGL moderno
- ✅ Sistema de iluminação
- ✅ Câmera em primeira pessoa
- ✅ Efeitos atmosféricos
- ✅ Otimizações gráficas

---

## 🚀 Próximas Fases

### Fase 2: Modelos FBX
1. Baixe 4 modelos do [Mixamo](https://www.mixamo.com/)
2. Coloque em `assets/models/`
3. Integre Assimp para carregá-los
4. Substitua os cubos

### Fase 3: Sombras
- Shadow mapping do sol
- Sombras dinâmicas dos personagens

### Fase 4: Otimizações
- LOD (Level of Detail)
- Frustum culling
- Instanced rendering

---

## 📝 Requisitos

- Python 3.7+
- OpenGL 2.0+
- GPU com suporte a shaders

---

## 👥 Autores

Desenvolvido como projeto acadêmico de Computação Gráfica.

---

## 📚 Referências

- [LearnOpenGL.com](https://learnopengl.com/)
- [PyOpenGL Documentation](http://pyopengl.sourceforge.net/)
- [Perlin Noise](https://en.wikipedia.org/wiki/Perlin_noise)

---

**Última atualização**: Novembro 2025
