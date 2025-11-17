"""
Lighting - Sistema de iluminação com ciclo dia/noite RÁPIDO
"""
import numpy as np
import math

class DayNightCycle:
    def __init__(self):
        # Tempo em minutos 
        # MUITO RÁPIDO: 1 minuto real = 60 segundos simulados!
        # 24 horas = 24 minutos reais
        self.elapsed_time = 0.0  # em minutos
        self.time_scale = 10000.0  # 1 minuto real = 1 minuto simulado (RÁPIDO!)

        self.sun_position = np.array([0, 0, 0], dtype=np.float32)
        self.sun_color = np.array([1, 1, 1], dtype=np.float32)
        self.sky_color = np.array([0.53, 0.81, 0.92], dtype=np.float32)
        self.sun_radius = 100

    def update(self, dt):
        """Atualiza o ciclo dia/noite (dt em segundos)"""
        # Converte segundos para minutos e multiplica por time_scale
        self.elapsed_time += (dt / 60.0) * self.time_scale

        # Reinicia depois de 1440 minutos (24 horas simuladas)
        if self.elapsed_time >= 1440:
            self.elapsed_time = 0.0

        self.update_sun_position()
        self.update_colors()

    def update_sun_position(self):
        """Atualiza posição do sol (leste → oeste)"""
        # Hora do dia (0-24)
        hour = (self.elapsed_time / 60.0)

        # Ângulo: 6h = -90° (leste), 18h = +90° (oeste)
        angle = ((hour - 6.0) / 12.0) * math.pi

        # Sol se move em uma semicírculo
        self.sun_position[0] = math.sin(angle) * self.sun_radius
        self.sun_position[1] = math.cos(angle) * self.sun_radius * 0.7
        self.sun_position[2] = 0

    def update_colors(self):
        """Atualiza cor do sol e céu baseado na hora"""
        hour = (self.elapsed_time / 60.0) % 24.0

        # Cores para diferentes horas do dia
        if hour < 6:  # Noite (00:00 - 06:00)
            t = hour / 6.0
            self.sky_color = np.array([
                0.1 + t * 0.5,
                0.1 + t * 0.3,
                0.3 + t * 0.3
            ], dtype=np.float32)
            self.sun_color = np.array([
                0.3 + t * 0.5,
                0.2 + t * 0.4,
                0.5
            ], dtype=np.float32)

        elif hour < 12:  # Amanhecer → Meio do dia (06:00 - 12:00)
            t = (hour - 6) / 6.0
            self.sky_color = np.array([
                0.6 * (1 - t) + 0.53 * t,
                0.4 * (1 - t) + 0.81 * t,
                0.6 * (1 - t) + 0.92 * t
            ], dtype=np.float32)
            self.sun_color = np.array([
                1.0,
                0.8 + t * 0.2,
                0.5 + t * 0.5
            ], dtype=np.float32)

        elif hour < 18:  # Meio do dia → Entardecer (12:00 - 18:00)
            t = (hour - 12) / 6.0
            self.sky_color = np.array([
                0.53 + t * 0.2,
                0.81 - t * 0.2,
                0.92 - t * 0.4
            ], dtype=np.float32)
            self.sun_color = np.array([
                1.0,
                0.8 - t * 0.3,
                0.5
            ], dtype=np.float32)

        else:  # Entardecer → Noite (18:00 - 23:59)
            t = (hour - 18) / 6.0
            self.sky_color = np.array([
                0.73 * (1 - t) + 0.1 * t,
                0.61 * (1 - t) + 0.1 * t,
                0.52 * (1 - t) + 0.3 * t
            ], dtype=np.float32)
            self.sun_color = np.array([
                0.8 * (1 - t) + 0.3 * t,
                0.5 * (1 - t) + 0.2 * t,
                0.5 * (1 - t) + 0.5 * t
            ], dtype=np.float32)

        # Garante valores entre 0 e 1
        self.sky_color = np.clip(self.sky_color, 0, 1)
        self.sun_color = np.clip(self.sun_color, 0, 1)

    def get_time_string(self):
        """Retorna a hora do dia como string"""
        hour = int((self.elapsed_time / 60.0) % 24)
        minute = int(self.elapsed_time % 60)
        return f"{hour:02d}:{minute:02d}"
