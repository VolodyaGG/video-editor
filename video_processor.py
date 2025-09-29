import ffmpeg
import os


class VideoProcessor:
    def __init__(self, input_video_path, background_path, logo_path, output_path='stream_output.mp4'):
        # Сохраняем пути к файлам
        self.input_video_path = input_video_path
        self.background_path = background_path
        self.logo_path = logo_path
        self.output_path = output_path
        
        # Проверяем, что все файлы существуют
        for path in [input_video_path, background_path, logo_path]:
            if not os.path.exists(path):
                print(f"Ошибка: Файл не найден: {path}")
                return
        
        # Загружаем все файлы в FFmpeg
        self.input_video = ffmpeg.input(input_video_path)  # основное видео
        self.background = ffmpeg.input(background_path)  # фоновое изображение
        self.logo = ffmpeg.input(logo_path)  # логотип
        
        # Проверяем наличие аудиопотока
        try:
            probe = ffmpeg.probe(input_video_path)
            audio_streams = [s for s in probe['streams'] if s['codec_type'] == 'audio']
            self.has_audio = len(audio_streams) > 0
            if self.has_audio:
                self.input_audio = ffmpeg.input(input_video_path)['a']  # звук из видео
            else:
                self.input_audio = None
                print("Предупреждение: Видео не содержит аудиопоток")
        except:
            self.has_audio = False
            self.input_audio = None
        
        # Настройки по умолчанию
        self.target_width = 1920  # ширина итогового видео
        self.target_height = 1080  # высота итогового видео
        self.video_scale = 0.6  # размер видео на фоне (60% от размера фона)
        self.logo_scale = 0.2  # размер логотипа (20% от размера фона)
        self.video_position = (0.5, 0.5)  # позиция видео (0.5 = центр)
        self.composite = None  # здесь будет итоговое видео

    @staticmethod
    def make_even(num):
        # FFmpeg требует четные числа для размеров видео
        return int(num) - (int(num) % 2)
        
    def set_resolution(self, width, height):
        self.target_width = self.make_even(width)
        self.target_height = self.make_even(height)

    def set_video_scale(self, scale):
        if not 0.05 <= scale <= 1.0:
            print("Ошибка: Масштаб должен быть между 0.05 и 1.0")
            return
        self.video_scale = scale

    def set_video_position(self, x, y):
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            print("Ошибка: Позиции должны быть между 0.0 и 1.0")
            return
        self.video_position = (x, y)

    def set_logo_scale(self, scale):
        if not 0.05 <= scale <= 1.0:
            print("Ошибка: Масштаб должен быть между 0.05 и 1.0")
            return
        self.logo_scale = scale

    def process_video(self):
        # Подготавливаем фоновое изображение
        # Масштабируем фон до нужного размера с сохранением пропорций
        '''
        Сохраняем пропорции, но могут появиться черные полосы
        bg = self.background.filter('scale', self.target_width, self.target_height, force_original_aspect_ratio='decrease')
        bg = bg.filter('pad', self.target_width, self.target_height, '(ow-iw)/2', '(oh-ih)/2', color='black')
        '''
        # Масштабируем фон так, чтобы он покрывал целевое разрешение
        bg = self.background.filter('scale', w=f'max({self.target_width},iw*{self.target_height}/ih)', h=self.target_height, force_original_aspect_ratio='increase')
        # Обрезаем фон до целевого размера, сохраняя центральную часть
        bg = bg.filter('crop', self.target_width, self.target_height, '(in_w-out_w)/2', '(in_h-out_h)/2')
        bg = bg.filter('setsar', sar=1)  # исправляем пропорции

        # Подготавливаем основное видео
        video_height = self.make_even(self.target_height * self.video_scale)  # вычисляем размер видео
        scaled_video = self.input_video.filter('scale', w=-1, h=video_height)  # масштабируем видео

        # Вычисляем где разместить видео на фоне
        video_x = f'({self.target_width} - w) * {self.video_position[0]}'  # позиция по X
        video_y = f'({self.target_height} - h) * {self.video_position[1]}'  # позиция по Y

        # Накладываем видео на фон
        self.composite = ffmpeg.overlay(bg, scaled_video, x=video_x, y=video_y)

    def add_logo(self, position=(0.95, 0.95), margin=20):
        # Добавляем логотип на видео
        # position - где разместить (0.0 = левый край, 1.0 = правый край)
        # margin - отступ от края в пикселях
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return

        # Вычисляем размер логотипа
        logo_w = self.make_even(self.target_width * self.logo_scale)  # ширина логотипа
        scaled_logo = self.logo.filter('scale', logo_w, -1)  # масштабируем логотип

        # Вычисляем где разместить логотип с учетом отступов
        x_expr = f'({self.target_width} - w) * {position[0]} - {margin}'  # позиция по X
        y_expr = f'({self.target_height} - h) * {position[1]} - {margin}'  # позиция по Y

        # Накладываем логотип на видео
        self.composite = ffmpeg.overlay(self.composite, scaled_logo, x=x_expr, y=y_expr)

    def add_text(self, text, position=(0.5, 0.05), font_name='fonts/Roboto-Regular.ttf',
                 font_size=0.05, font_color='white', outline_width=None,
                 outline_color=None, box_color=None, margin=10):
        # Добавляем текст на видео
        # position - где разместить (0.5 = центр, 0.0 = левый край, 1.0 = правый край)
        # margin - отступ от края в пикселях
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return

        # Проверяем шрифт - только файлы из папки fonts
        if not os.path.isabs(font_name):
            font_path = os.path.abspath(font_name)
        else:
            font_path = font_name

        # Вычисляем размер шрифта в пикселях
        fontsize = int(self.target_height * font_size)

        # Создаем параметры для текста
        text_params = {
            'text': text,
            'fontsize': fontsize,
            'fontcolor': font_color,
            'fontfile': font_path
        }

        # Добавляем контур вокруг текста (если нужен)
        if outline_width and outline_width > 0 and outline_color:
            text_params.update({'borderw': outline_width, 'bordercolor': outline_color})
        
        # Добавляем подложку под текст (если нужна)
        if box_color and box_color.strip():
            text_params.update({'box': '1', 'boxcolor': box_color, 'boxborderw': '5'})

        # Вычисляем где разместить текст на экране
        # Используем простую формулу для позиционирования
        x_expr = f'({self.target_width} - text_w) * {position[0]}'  # позиция по X
        y_expr = f'({self.target_height} - text_h) * {position[1]}'  # позиция по Y

        # Добавляем отступы от краев, чтобы текст не прилипал к краю экрана
        if position[0] == 0.0:  # если текст слева
            x_expr = f'{margin}'
        elif position[0] == 1.0:  # если текст справа
            x_expr = f'{self.target_width} - text_w - {margin}'
        if position[1] == 0.0:  # если текст сверху
            y_expr = f'{margin}'
        elif position[1] == 1.0:  # если текст снизу
            y_expr = f'{self.target_height} - text_h - {margin}'

        # Сохраняем координаты в параметры
        text_params['x'] = x_expr
        text_params['y'] = y_expr

        # Добавляем текст на видео
        self.composite = self.composite.filter('drawtext', **text_params)

    def export_preview(self, duration=5):
        # Создаем короткий предпросмотр видео
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return
        
        # Настраиваем параметры экспорта
        export_params = self.configure_export_params()
        export_params['t'] = duration  # ограничиваем длительность
        
        # Создаем видео с наложенными элементами
        if self.has_audio:
            ffmpeg.output(self.composite, self.input_audio, self.output_path,
                          **export_params).overwrite_output().run()
        else:
            ffmpeg.output(self.composite, self.output_path,
                          **export_params).overwrite_output().run()
        
        print(f"Предпросмотр готов: {self.output_path}")
        print(f"Длительность: {duration} сек")

    def set_encoding_params(self, vcodec='libx264', preset='medium', video_bitrate='4M', audio_bitrate='192k'):
        # Настраиваем параметры кодирования видео
        self.vcodec = vcodec  # видеокодек 
        self.preset = preset  # скорость кодирования 
        self.video_bitrate = video_bitrate  # битрейт видео 
        self.audio_bitrate = audio_bitrate  # битрейт аудио 

    def configure_export_params(self, vcodec=None, preset=None, video_bitrate=None, audio_bitrate=None):
        # Создаем параметры для экспорта видео
        return {
            'vcodec': vcodec or getattr(self, 'vcodec', 'libx264'),  # видеокодек
            'preset': preset or getattr(self, 'preset', 'medium'),  # скорость кодирования
            'b:v': video_bitrate or getattr(self, 'video_bitrate', '4M'),  # битрейт видео
            'maxrate': video_bitrate or getattr(self, 'video_bitrate', '4M'),  # максимальный битрейт
            'bufsize': video_bitrate or getattr(self, 'video_bitrate', '4M'),  # размер буфера
            'acodec': 'aac',  # аудиокодек
            'b:a': audio_bitrate or getattr(self, 'audio_bitrate', '192k'),  # битрейт аудио
            'pix_fmt': 'yuv420p',  # формат пикселей (совместимость)
            'movflags': '+faststart'  # оптимизация для веб-просмотра
        }

    def export(self, output_path=None):
        # Создаем финальное видео со всеми наложениями
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return
            
        # Настраиваем параметры экспорта
        export_params = self.configure_export_params()
        output_path = output_path or self.output_path  # используем переданный путь или по умолчанию
        
        # Создаем итоговое видео с фоном, основным видео, логотипом и текстом
        if self.has_audio:
            ffmpeg.output(self.composite, self.input_audio, output_path,
                          **export_params).overwrite_output().run()
        else:
            ffmpeg.output(self.composite, output_path,
                          **export_params).overwrite_output().run()
        
        print(f"Видео готово: {output_path}")
        print(f"Разрешение: {self.target_width}x{self.target_height}")
        print(f"Кодек: {export_params['vcodec']}, Пресет: {export_params['preset']}, Битрейт: {export_params['b:v']}")

if __name__ == "__main__":
    processor = VideoProcessor(
        input_video_path='video.mp4',
        background_path='bg.jpg',
        logo_path='logo.png'
    )

    processor.set_resolution(1920, 1080)
    processor.set_video_scale(0.6)
    processor.set_video_position(0.5, 0.5)  # центр

    processor.process_video()

    # Текст сверху по центру (x=0.5, y=0.05)
    processor.add_text(
        text="Название мероприятия",
        position=(0.5, 0.05),
        font_name='fonts/Roboto-Bold.ttf',
        font_size=0.05,
        font_color='white',
        outline_width=2,
        outline_color='black'
    )

    # Логотип в правом нижнем углу (x=0.95, y=0.95)
    processor.add_logo(position=(0.95, 0.95), margin=20)

    processor.export()