import pygame
import math
import datetime
from tools import flood_fill # Импортируем нашу функцию заливки

def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Моя Рисовалка (TSIS 2)")
    clock = pygame.time.Clock()
    
    pygame.font.init()
    font = pygame.font.SysFont("arial", 18) 
    
    canvas = pygame.Surface((800, 600))
    canvas.fill((255, 255, 255)) 
    
    # --- СОСТОЯНИЯ ПРИЛОЖЕНИЯ ---
    current_tool = 'brush'      # Инструменты: 'brush', 'line', 'fill', 'text'
    brush_shape = 'pencil'      # Формы для кисти: 'pencil', 'circle', 'rect', и т.д.
    brush_size = 5              # Размеры: 2 (Small), 5 (Medium), 10 (Large)
    color = (0, 0, 255)       
    last_pos = None           
    show_help = True          
    
    # Для инструмента "Линия"
    line_start = None
    
    # Для инструмента "Текст"
    is_typing = False
    text_pos = None
    current_text = ""

    instructions = [
        "H - Скрыть/Показать подсказку | Ctrl+S - Сохранить холст",
        "--- ИНСТРУМЕНТЫ ---",
        "P - Карандаш (линии) | L - Прямая линия | F - Заливка | T - Текст",
        "--- ФОРМЫ (Кисти) ---",
        "C - Круг | Q - Квадрат",
        "1 - Квадрат | 2 - Прям. треугольник | 3 - Равностор. треуг. | 4 - Ромб",
        "--- РАЗМЕР И ЦВЕТ ---",
        "UP - Крупнее | DOWN - Меньше",
        "R - Красный | G - Зеленый | B - Синий | E - Ластик",
        "Пробел - Очистить холст"
    ]
    
    while True:
        pressed = pygame.key.get_pressed()
        ctrl_held = pressed[pygame.K_LCTRL] or pressed[pygame.K_RCTRL]
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            
            if event.type == pygame.KEYDOWN:
                # 1. ОБРАБОТКА ВВОДА ТЕКСТА (Блокирует другие хоткеи)
                if is_typing:
                    if event.key == pygame.K_RETURN:
                        # Фиксируем текст на холсте
                        if current_text:
                            txt_surface = font.render(current_text, True, color)
                            canvas.blit(txt_surface, text_pos)
                        is_typing = False
                        current_text = ""
                    elif event.key == pygame.K_ESCAPE:
                        # Отмена ввода
                        is_typing = False
                        current_text = ""
                    elif event.key == pygame.K_BACKSPACE:
                        current_text = current_text[:-1]
                    else:
                        current_text += event.unicode
                    continue # Пропускаем остальные клавиши, пока печатаем
                
                # 2. СОХРАНЕНИЕ (Ctrl+S)
                if event.key == pygame.K_s and ctrl_held:
                    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                    filename = f"canvas_{timestamp}.png"
                    pygame.image.save(canvas, filename)
                    print(f"✅ Холст сохранен как: {filename}")
                    continue

                if event.key == pygame.K_ESCAPE:
                    return
                
                # 3. ХОТКЕИ УПРАВЛЕНИЯ
                if event.key == pygame.K_h:
                    show_help = not show_help
                elif event.key == pygame.K_SPACE:
                    canvas.fill((255, 255, 255))
                
                # Цвета
                elif event.key == pygame.K_r: color = (255, 0, 0)       
                elif event.key == pygame.K_g: color = (0, 255, 0)       
                elif event.key == pygame.K_b: color = (0, 0, 255)       
                elif event.key == pygame.K_e: color = (255, 255, 255)   
                
                # Инструменты
                elif event.key == pygame.K_p: current_tool, brush_shape = 'brush', 'pencil'
                elif event.key == pygame.K_l: current_tool = 'line'
                elif event.key == pygame.K_f: current_tool = 'fill'
                elif event.key == pygame.K_t: current_tool = 'text'
                
                # Фигуры
                elif event.key == pygame.K_c: current_tool, brush_shape = 'brush', 'circle'
                elif event.key == pygame.K_q: current_tool, brush_shape = 'brush', 'rect'
                elif event.key == pygame.K_1: current_tool, brush_shape = 'brush', 'square'
                elif event.key == pygame.K_2: current_tool, brush_shape = 'brush', 'right_triangle'
                elif event.key == pygame.K_3: current_tool, brush_shape = 'brush', 'eq_triangle'
                elif event.key == pygame.K_4: current_tool, brush_shape = 'brush', 'rhombus'
                
                # Размеры кисти
                # --- ИЗМЕНЕНИЕ ТОЛЩИНЫ КИСТИ ---
                elif event.key == pygame.K_UP:
                    brush_size = min(200, brush_size + 5) 
                elif event.key == pygame.K_DOWN:
                    brush_size = max(2, brush_size - 5)
            
            # --- ЛОГИКА МЫШИ ---
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Если начали кликать мышкой, отменяем незавершенный текст
                if current_tool != 'text' and is_typing:
                    is_typing = False
                    current_text = ""

                if current_tool == 'brush':
                    if brush_shape == 'pencil':
                        pygame.draw.circle(canvas, color, event.pos, brush_size // 2)
                    else:
                        drawLineBetween(canvas, event.pos, event.pos, brush_size, color, brush_shape)
                    last_pos = event.pos
                
                elif current_tool == 'line':
                    line_start = event.pos
                
                elif current_tool == 'fill':
                    flood_fill(canvas, event.pos, color)
                
                elif current_tool == 'text':
                    is_typing = True
                    text_pos = event.pos
                    current_text = ""
            
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if current_tool == 'brush':
                    last_pos = None
                elif current_tool == 'line' and line_start:
                    # Финальная отрисовка линии на холст
                    pygame.draw.line(canvas, color, line_start, event.pos, brush_size)
                    line_start = None
            
            if event.type == pygame.MOUSEMOTION:
                if pygame.mouse.get_pressed()[0]: 
                    current_pos = event.pos
                    if current_tool == 'brush' and last_pos is not None:
                        if brush_shape == 'pencil':
                            pygame.draw.line(canvas, color, last_pos, current_pos, brush_size)
                            # Рисуем круги на стыках для гладкости карандаша
                            pygame.draw.circle(canvas, color, current_pos, brush_size // 2)
                        else:
                            drawLineBetween(canvas, last_pos, current_pos, brush_size, color, brush_shape)
                        last_pos = current_pos

        # --- ОТРИСОВКА ---
        screen.blit(canvas, (0, 0))
        
        # Превью для прямой линии
        if current_tool == 'line' and line_start and pygame.mouse.get_pressed()[0]:
            pygame.draw.line(screen, color, line_start, pygame.mouse.get_pos(), brush_size)
            
        # Превью для текста (поверх всего)
        if is_typing and text_pos:
            # Рисуем мигающий курсор
            cursor = "|" if pygame.time.get_ticks() % 1000 < 500 else ""
            txt_surface = font.render(current_text + cursor, True, color)
            screen.blit(txt_surface, text_pos)
        
        if show_help:
            y_offset = 10 
            for line in instructions:
                # Если строка начинается с "---", делаем ее жирнее цветом
                text_color = (0, 100, 200) if line.startswith("---") else (50, 50, 50)
                text_surface = font.render(line, True, text_color) 
                
                # Добавляем белый фон под текст, чтобы он читался поверх рисунков
                pygame.draw.rect(screen, (240, 240, 240), (8, y_offset - 2, text_surface.get_width() + 4, 22))
                screen.blit(text_surface, (10, y_offset))
                y_offset += 25 
                
        pygame.display.flip()
        clock.tick(120)

def drawLineBetween(surface, start, end, width, color, brush_shape):
    """Твоя функция для отрисовки фигур-кистей через интерполяцию."""
    dx = start[0] - end[0]
    dy = start[1] - end[1]
    iterations = max(abs(dx), abs(dy))
    
    if iterations == 0:
        iterations = 1
        
    for i in range(iterations):
        progress = 1.0 * i / iterations
        aprogress = 1 - progress
        
        x = int(aprogress * start[0] + progress * end[0])
        y = int(aprogress * start[1] + progress * end[1])
        
        if brush_shape == 'circle':
            pygame.draw.circle(surface, color, (x, y), width)
            
        elif brush_shape == 'rect' or brush_shape == 'square':
            rect = pygame.Rect(x - width, y - width, width * 2, width * 2)
            pygame.draw.rect(surface, color, rect)
            
        elif brush_shape == 'right_triangle':
            points = [
                (x - width, y - width), 
                (x - width, y + width), 
                (x + width, y + width)
            ]
            pygame.draw.polygon(surface, color, points)
            
        elif brush_shape == 'eq_triangle':
            x_offset = int(width * 0.866)
            y_offset = int(width * 0.5)
            points = [
                (x, y - width),
                (x - x_offset, y + y_offset),
                (x + x_offset, y + y_offset)
            ]
            pygame.draw.polygon(surface, color, points)
            
        elif brush_shape == 'rhombus':
            points = [
                (x, y - width),
                (x + width, y),
                (x, y + width),
                (x - width, y) 
            ]
            pygame.draw.polygon(surface, color, points)

if __name__ == "__main__":
    main()