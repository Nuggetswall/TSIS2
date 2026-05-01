import pygame
from collections import deque

def flood_fill(surface, start_pos, fill_color):
    """
    Алгоритм заливки области.
    Использует get_at и set_at, как указано в требованиях TSIS 2.
    """
    start_color = surface.get_at(start_pos)
    
    # Если кликнули по цвету, который совпадает с цветом заливки - ничего не делаем
    if start_color == fill_color:
        return

    width = surface.get_width()
    height = surface.get_height()
    
    # Используем очередь для обхода пикселей (чтобы не было ошибки рекурсии)
    queue = deque([start_pos])
    # Множество для быстрого отслеживания уже посещенных пикселей
    visited = set([start_pos])

    # Блокируем поверхность для более быстрого доступа к пикселям (оптимизация set_at/get_at)
    surface.lock()

    while queue:
        x, y = queue.popleft()
        
        if surface.get_at((x, y)) == start_color:
            surface.set_at((x, y), fill_color)
            
            # Проверяем 4 соседних пикселя (верх, низ, лево, право)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if (nx, ny) not in visited:
                        queue.append((nx, ny))
                        visited.add((nx, ny))

    surface.unlock()