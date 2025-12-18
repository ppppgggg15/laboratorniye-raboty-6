import pygame
import sys
import base64
import struct
from typing import List, Tuple

class RC5WithHashApp:
    def __init__(self):
        pygame.init()
        self.width, self.height = 1069, 1074
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Поточный шифр + Хеш Мейера–Матиаса")
        
        # Цвета
        self.BG_COLOR = (40, 44, 52)
        self.PANEL_COLOR = (30, 33, 40)
        self.TEXT_COLOR = (220, 220, 220)
        self.INPUT_COLOR = (50, 54, 63)
        self.BUTTON_COLOR = (86, 98, 246)
        self.BUTTON_HOVER_COLOR = (105, 116, 255)
        self.BORDER_COLOR = (86, 98, 246)
        
        # Шрифты
        self.font = pygame.font.SysFont('Arial', 20)
        self.title_font = pygame.font.SysFont('Arial', 24, bold=True)
        
        # Данные приложения
        self.input_text = ""
        self.key = ""
        self.encrypted_output = ""
        
        # Поля ввода
        self.input_rect = pygame.Rect(20, 100, self.width - 40, 200)
        self.output_rect = pygame.Rect(20, 400, self.width - 40, 200)
        self.key_rect = pygame.Rect(20, 320, self.width - 40, 40)
        
        # Кнопки
        self.buttons = {
            'encrypt': {'rect': pygame.Rect(20, 20, 150, 40), 'text': 'Зашифровать'},
            'decrypt': {'rect': pygame.Rect(180, 20, 150, 40), 'text': 'Дешифровать'},
            'hash': {'rect': pygame.Rect(340, 20, 150, 40), 'text': 'Хешировать'},
            'close': {'rect': pygame.Rect(self.width - 170, 320, 150, 40), 'text': 'Выход'},
        }
        
        self.running = True
        self.active_input = None  # Активное поле ввода: 'text', 'key', или None
        
        # Инициализация
        self.encryptor = None
        self.decryptor = None
        self.hasher = MeyerMatyasHasher()
    
    def draw_button(self, rect, text, hover=False):
        """Рисует кнопку"""
        color = self.BUTTON_HOVER_COLOR if hover else self.BUTTON_COLOR
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        pygame.draw.rect(self.screen, self.BORDER_COLOR, rect, 2, border_radius=8)
        
        text_surf = self.font.render(text, True, self.TEXT_COLOR)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)
    
    def draw_text_area(self, rect, text, label):
        """Рисует область текста"""
        # Фон
        pygame.draw.rect(self.screen, self.INPUT_COLOR, rect, border_radius=8)
        pygame.draw.rect(self.screen, self.BORDER_COLOR, rect, 2, border_radius=8)
        
        # Заголовок
        label_surf = self.font.render(label, True, self.TEXT_COLOR)
        self.screen.blit(label_surf, (rect.x, rect.y - 25))
        
        # Текст
        text_lines = self.wrap_text(text, rect.width - 20)
        for i, line in enumerate(text_lines[:8]):  # Ограничиваем 8 строками
            text_surf = self.font.render(line, True, self.TEXT_COLOR)
            self.screen.blit(text_surf, (rect.x + 10, rect.y + 10 + i * 25))
    
    def draw_input_field(self, rect, text, label):
        """Рисует поле ввода"""
        # Фон
        pygame.draw.rect(self.screen, self.INPUT_COLOR, rect, border_radius=8)
        pygame.draw.rect(self.screen, self.BORDER_COLOR, rect, 2, border_radius=8)
        
        # Заголовок
        label_surf = self.font.render(label, True, self.TEXT_COLOR)
        self.screen.blit(label_surf, (rect.x, rect.y - 25))
        
        # Текст
        display_text = text
        text_surf = self.font.render(display_text, True, self.TEXT_COLOR)
        
        # Обрезаем текст, если он слишком длинный
        if text_surf.get_width() > rect.width - 20:
            while text_surf.get_width() > rect.width - 20 and len(display_text) > 1:
                display_text = display_text[:-1]
                text_surf = self.font.render(display_text, True, self.TEXT_COLOR)
        
        self.screen.blit(text_surf, (rect.x + 10, rect.y + 10))
        
        # Курсор, если активно
        if self.active_input == 'key':
            cursor_pos = text_surf.get_width() + 15
            pygame.draw.line(self.screen, self.TEXT_COLOR, 
                            (rect.x + cursor_pos, rect.y + 10),
                            (rect.x + cursor_pos, rect.y + rect.height - 10), 2)
    
    def wrap_text(self, text, max_width):
        """Переносит текст по словам"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surf = self.font.render(test_line, True, self.TEXT_COLOR)
            
            if test_surf.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word] if len(word) * 15 <= max_width else [word[:max_width//15]]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else ['']
    
    def handle_events(self):
        """Обрабатывает события"""
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Проверка кликов по кнопкам
                if self.buttons['close']['rect'].collidepoint(mouse_pos):
                    self.running = False
                
                elif self.buttons['encrypt']['rect'].collidepoint(mouse_pos):
                    try:
                        self.encryptor = RC5Encryptor(self.key)
                        self.encrypted_output = self.encryptor.execute(self.input_text)
                    except Exception as e:
                        self.encrypted_output = f"Ошибка шифрования: {str(e)}"
                
                elif self.buttons['decrypt']['rect'].collidepoint(mouse_pos):
                    try:
                        self.decryptor = RC5Decryptor(self.key)
                        self.encrypted_output = self.decryptor.execute(self.encrypted_output if self.encrypted_output else self.input_text)
                    except Exception as e:
                        self.encrypted_output = f"Ошибка дешифрования: {str(e)}"
                
                elif self.buttons['hash']['rect'].collidepoint(mouse_pos):
                    try:
                        self.encrypted_output = self.hasher.hash(self.input_text)
                    except Exception as e:
                        self.encrypted_output = f"Ошибка хеширования: {str(e)}"
                
                # Проверка кликов по полям ввода
                elif self.input_rect.collidepoint(mouse_pos):
                    self.active_input = 'text'
                elif self.key_rect.collidepoint(mouse_pos):
                    self.active_input = 'key'
                else:
                    self.active_input = None
            
            elif event.type == pygame.KEYDOWN:
                if self.active_input == 'text':
                    if event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif event.key == pygame.K_v and pygame.key.get_mods() & pygame.KMOD_CTRL:
                        # Вставка из буфера обмена
                        try:
                            import pyperclip
                            self.input_text += pyperclip.paste()
                        except:
                            pass
                    else:
                        self.input_text += event.unicode
                
                elif self.active_input == 'key':
                    if event.key == pygame.K_BACKSPACE:
                        self.key = self.key[:-1]
                    elif event.key == pygame.K_v and pygame.key.get_mods() & pygame.KMOD_CTRL:
                        # Вставка из буфера обмена
                        try:
                            import pyperclip
                            self.key += pyperclip.paste()
                        except:
                            pass
                    else:
                        self.key += event.unicode
    
    def draw(self):
        """Рисует интерфейс"""
        self.screen.fill(self.BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()
        
        # Заголовок
        title = self.title_font.render("Поточный шифр + Хеш Мейера–Матиаса", True, self.TEXT_COLOR)
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 10))
        
        # Инструкция
        instruction = "Шифр RC5. Введите текст для зашифровки/дешифровки (только русские буквы)"
        instr_surf = self.font.render(instruction, True, (180, 180, 220))
        self.screen.blit(instr_surf, (20, 50))
        
        # Кнопки
        for btn_id, btn_data in self.buttons.items():
            hover = btn_data['rect'].collidepoint(mouse_pos)
            self.draw_button(btn_data['rect'], btn_data['text'], hover)
        
        # Поле ввода ключа
        self.draw_input_field(self.key_rect, self.key, "Введите секретный ключ (макс. 16 символов)")
        
        # Информация о хеш-функции
        hash_info = "Хэш функция: Шифр Мейера–Матиаса"
        hash_surf = self.font.render(hash_info, True, (180, 180, 220))
        self.screen.blit(hash_surf, (20, 370))
        
        # Поле ввода сообщения
        self.draw_text_area(self.input_rect, self.input_text, "Исходный текст")
        
        # Поле вывода результата
        self.draw_text_area(self.output_rect, self.encrypted_output, "Результат (зашифрованный / дешифрованный / хеш)")
        
        # Техническая информация
        tech_info = "RC5: w=32, r=12, b=16 | Блок: 8 байт | Хеш: 16 шестнадцатеричных символов"
        tech_surf = self.font.render(tech_info, True, (150, 150, 150))
        self.screen.blit(tech_surf, (20, self.height - 30))
    
    def run(self):
        """Главный цикл приложения"""
        clock = pygame.time.Clock()
        
        while self.running:
            self.handle_events()
            self.draw()
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        sys.exit()


class RC5Base:
    """Базовый класс для RC5 алгоритма"""
    def __init__(self):
        # Константы RC5
        self.WORD_SIZE = 32  # Размер слова в битах (w)
        self.ROUNDS = 12     # Количество раундов (r)
        self.KEY_LEN = 16    # Длина ключа в байтах (b)
        
        # Константы для генерации ключа
        self.P = 0xB7E15163  # Константа P для w=32
        self.Q = 0x9E3779B9  # Константа Q для w=32
        
        # Вычисляемые константы
        self.BYTES_PER_WORD = self.WORD_SIZE // 8
        self.T = 2 * (self.ROUNDS + 1)  # Размер массива S
    
    def _rotate_left(self, x: int, y: int) -> int:
        """Циклический сдвиг влево"""
        s = y & (self.WORD_SIZE - 1)
        return ((x << s) | (x >> (self.WORD_SIZE - s))) & 0xFFFFFFFF
    
    def _rotate_right(self, x: int, y: int) -> int:
        """Циклический сдвиг вправо"""
        s = y & (self.WORD_SIZE - 1)
        return ((x >> s) | (x << (self.WORD_SIZE - s))) & 0xFFFFFFFF
    
    def _key_schedule(self, key: bytes) -> List[int]:
        """Генерация расписания ключей"""
        # Приводим ключ к нужной длине
        key_bytes = key[:self.KEY_LEN]
        if len(key_bytes) < self.KEY_LEN:
            key_bytes = key_bytes.ljust(self.KEY_LEN, b'\x00')
        
        # Разбиваем ключ на слова
        c = max(1, (len(key_bytes) + self.BYTES_PER_WORD - 1) // self.BYTES_PER_WORD)
        L = [0] * c
        
        # Заполняем массив L словами из ключа (little-endian)
        for i in range(len(key_bytes) - 1, -1, -1):
            L[i // self.BYTES_PER_WORD] = ((L[i // self.BYTES_PER_WORD] << 8) + key_bytes[i]) & 0xFFFFFFFF
        
        # Инициализируем массив S
        S = [0] * self.T
        S[0] = self.P
        
        for i in range(1, self.T):
            S[i] = (S[i - 1] + self.Q) & 0xFFFFFFFF
        
        # Смешиваем ключ с массивом S
        n = max(self.T, c)
        A = B = 0
        i = j = 0
        
        for _ in range(3 * n):
            A = S[i] = self._rotate_left((S[i] + A + B) & 0xFFFFFFFF, 3)
            B = L[j] = self._rotate_left((L[j] + A + B) & 0xFFFFFFFF, (A + B) & (self.WORD_SIZE - 1))
            i = (i + 1) % self.T
            j = (j + 1) % c
        
        return S


class RC5Encryptor(RC5Base):
    """Класс для шифрования RC5"""
    def __init__(self, input_key: str):
        super().__init__()
        self.key_schedule = self._key_schedule(input_key.encode('utf-8'))
    
    def execute(self, message: str) -> str:
        """Шифрование сообщения"""
        if not message:
            return ""
        
        # Преобразуем сообщение в байты
        plain_bytes = message.encode('utf-8')
        
        # Добавляем padding до размера блока (8 байт)
        block_size = 8
        pad_len = (block_size - (len(plain_bytes) % block_size)) % block_size
        data = plain_bytes + bytes([0] * pad_len)
        
        # Шифруем блоки
        cipher_bytes = bytearray()
        for i in range(0, len(data), block_size):
            block = data[i:i + block_size]
            encrypted_block = self._encrypt_block(block)
            cipher_bytes.extend(encrypted_block)
        
        # Возвращаем в base64
        return base64.b64encode(cipher_bytes).decode('utf-8')
    
    def _encrypt_block(self, block: bytes) -> bytes:
        """Шифрование одного блока"""
        # Дополняем блок до 8 байт если нужно
        if len(block) < 8:
            block = block.ljust(8, b'\x00')
        
        # Разбиваем на два слова
        A = int.from_bytes(block[:4], 'little')
        B = int.from_bytes(block[4:], 'little')
        
        # Начальное преобразование
        A = (A + self.key_schedule[0]) & 0xFFFFFFFF
        B = (B + self.key_schedule[1]) & 0xFFFFFFFF
        
        # Основные раунды
        for i in range(1, self.ROUNDS + 1):
            A = (self._rotate_left(A ^ B, B & (self.WORD_SIZE - 1)) + self.key_schedule[2 * i]) & 0xFFFFFFFF
            B = (self._rotate_left(B ^ A, A & (self.WORD_SIZE - 1)) + self.key_schedule[2 * i + 1]) & 0xFFFFFFFF
        
        # Собираем результат
        result = bytearray()
        result.extend(A.to_bytes(4, 'little'))
        result.extend(B.to_bytes(4, 'little'))
        
        return bytes(result)


class RC5Decryptor(RC5Base):
    """Класс для дешифрования RC5"""
    def __init__(self, input_key: str):
        super().__init__()
        self.key_schedule = self._key_schedule(input_key.encode('utf-8'))
    
    def execute(self, cipher_text: str) -> str:
        """Дешифрование сообщения"""
        if not cipher_text:
            return ""
        
        try:
            # Декодируем из base64
            cipher_bytes = base64.b64decode(cipher_text)
        except:
            return "Ошибка: некорректный base64"
        
        # Дешифруем блоки
        block_size = 8
        plain_bytes = bytearray()
        
        for i in range(0, len(cipher_bytes), block_size):
            block = cipher_bytes[i:i + block_size]
            decrypted_block = self._decrypt_block(block)
            plain_bytes.extend(decrypted_block)
        
        # Удаляем padding
        while plain_bytes and plain_bytes[-1] == 0:
            plain_bytes.pop()
        
        # Преобразуем в строку
        try:
            return plain_bytes.decode('utf-8')
        except:
            return "Ошибка: не удалось декодировать как UTF-8"
    
    def _decrypt_block(self, block: bytes) -> bytes:
        """Дешифрование одного блока"""
        if len(block) < 8:
            block = block.ljust(8, b'\x00')
        
        # Разбиваем на два слова
        A = int.from_bytes(block[:4], 'little')
        B = int.from_bytes(block[4:], 'little')
        
        # Обратные раунды
        for i in range(self.ROUNDS, 0, -1):
            B = self._rotate_right((B - self.key_schedule[2 * i + 1]) & 0xFFFFFFFF, A & (self.WORD_SIZE - 1)) ^ A
            A = self._rotate_right((A - self.key_schedule[2 * i]) & 0xFFFFFFFF, B & (self.WORD_SIZE - 1)) ^ B
        
        # Обратное начальное преобразование
        B = (B - self.key_schedule[1]) & 0xFFFFFFFF
        A = (A - self.key_schedule[0]) & 0xFFFFFFFF
        
        # Собираем результат
        result = bytearray()
        result.extend(A.to_bytes(4, 'little'))
        result.extend(B.to_bytes(4, 'little'))
        
        return bytes(result)


class MeyerMatyasHasher:
    """Реализация хеш-функции Мейера–Матиаса на основе RC5"""
    
    def __init__(self):
        # Константы RC5 для хеширования
        self.ROUNDS = 12
        self.T = 2 * (self.ROUNDS + 1)
        self.BLOCK_SIZE = 8
    
    def hash(self, message: str) -> str:
        """Вычисление хеша по алгоритму Мейера–Матиаса"""
        if not message:
            return "0000000000000000"
        
        # Преобразуем сообщение в байты
        data = message.encode('utf-8')
        
        # Добавляем padding до размера блока
        pad_len = (self.BLOCK_SIZE - (len(data) % self.BLOCK_SIZE)) % self.BLOCK_SIZE
        padded = bytearray(data)
        padded.extend([0] * pad_len)
        
        # Начальное значение хеша H0 = 0
        H = bytearray([0] * self.BLOCK_SIZE)
        
        # Обрабатываем сообщение блоками
        for i in range(0, len(padded), self.BLOCK_SIZE):
            Mi = padded[i:i + self.BLOCK_SIZE]
            
            # Генерация ключевого расписания из H
            key = bytearray(H)
            # Дополняем ключ до 16 байт нулями если нужно
            if len(key) < 16:
                key.extend([0] * (16 - len(key)))
            
            # Получаем расписание ключей
            Q = self._key_schedule(bytes(key))
            
            # Шифрование блока Mi с использованием Q
            Ci = self._encrypt_block_rc5(Q, Mi)
            
            # Обновление хеша: Hi = Ci XOR Mi
            for j in range(self.BLOCK_SIZE):
                H[j] = Ci[j] ^ Mi[j]
        
        # Преобразуем в шестнадцатеричную строку
        hex_string = H.hex().upper()
        
        return hex_string
    
    def _rotate_left(self, x: int, y: int) -> int:
        """Циклический сдвиг влево"""
        s = y & 31
        return ((x << s) | (x >> (32 - s))) & 0xFFFFFFFF
    
    def _key_schedule(self, key: bytes) -> List[int]:
        """Генерация расписания ключей (аналогично RC5)"""
        BYTES_PER_WORD = 4
        KEY_LEN = 16
        
        # Приводим ключ к нужной длине
        key_bytes = key[:KEY_LEN]
        if len(key_bytes) < KEY_LEN:
            key_bytes = key_bytes.ljust(KEY_LEN, b'\x00')
        
        # Разбиваем ключ на слова
        c = max(1, (len(key_bytes) + BYTES_PER_WORD - 1) // BYTES_PER_WORD)
        L = [0] * c
        
        # Заполняем массив L словами из ключа (little-endian)
        for i in range(len(key_bytes) - 1, -1, -1):
            L[i // BYTES_PER_WORD] = ((L[i // BYTES_PER_WORD] << 8) + key_bytes[i]) & 0xFFFFFFFF
        
        # Инициализируем массив S
        S = [0] * self.T
        P = 0xB7E15163
        Q = 0x9E3779B9
        S[0] = P
        
        for i in range(1, self.T):
            S[i] = (S[i - 1] + Q) & 0xFFFFFFFF
        
        # Смешиваем ключ с массивом S
        n = max(self.T, c)
        A = B = 0
        i_idx = j = 0
        
        for _ in range(3 * n):
            A = S[i_idx] = self._rotate_left((S[i_idx] + A + B) & 0xFFFFFFFF, 3)
            B = L[j] = self._rotate_left((L[j] + A + B) & 0xFFFFFFFF, (A + B) & 31)
            i_idx = (i_idx + 1) % self.T
            j = (j + 1) % c
        
        return S
    
    def _encrypt_block_rc5(self, Q: List[int], block: bytes) -> bytes:
        """Шифрование одного блока RC5"""
        # Дополняем блок до 8 байт если нужно
        if len(block) < 8:
            block = block.ljust(8, b'\x00')
        
        # Разбиваем на два слова
        A = int.from_bytes(block[:4], 'little')
        B = int.from_bytes(block[4:], 'little')
        
        # Начальное преобразование
        A = (A + Q[0]) & 0xFFFFFFFF
        B = (B + Q[1]) & 0xFFFFFFFF
        
        # Основные раунды
        for i in range(1, self.ROUNDS + 1):
            A = (self._rotate_left(A ^ B, B & 31) + Q[2 * i]) & 0xFFFFFFFF
            B = (self._rotate_left(B ^ A, A & 31) + Q[2 * i + 1]) & 0xFFFFFFFF
        
        # Собираем результат
        result = bytearray()
        result.extend(A.to_bytes(4, 'little'))
        result.extend(B.to_bytes(4, 'little'))
        
        return bytes(result)


if __name__ == "__main__":
    # Проверка наличия необходимых библиотек
    try:
        import pygame
    except ImportError:
        print("Ошибка: PyGame не установлен. Установите его командой:")
        print("pip install pygame")
        sys.exit(1)
    
    app = RC5WithHashApp()
    app.run()