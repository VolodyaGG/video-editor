import ffmpeg
import os


class VideoProcessor:
    def __init__(self, input_video_path, background_path, logo_path, output_path='stream_output.mp4'):
        # Инициализация процессора видео
        self.input_video_path = input_video_path
        self.background_path = background_path
        self.logo_path = logo_path
        self.output_path = output_path
        
        # Проверяем существование файлов
        for path in [input_video_path, background_path, logo_path]:
            if not os.path.exists(path):
                print(f"Ошибка: Файл не найден: {path}")
                return
        
        # Инициализируем ffmpeg потоки
        self.input_video = ffmpeg.input(input_video_path)
        self.input_audio = ffmpeg.input(input_video_path)['a']
        self.background = ffmpeg.input(background_path)
        self.logo = ffmpeg.input(logo_path)
        
        # Параметры по умолчанию
        self.target_width = 1920
        self.target_height = 1080
        self.video_scale = 0.6
        self.logo_scale = 0.2
        self.video_position = (0.5, 0.5)  # x, y в процентах
        self.composite = None

    @staticmethod
    def make_even(num):
        # Функция для четных размеров (требование x264)
        return int(num) - (int(num) % 2)
        
    def set_resolution(self, width, height):
        # Установка целевого разрешения
        self.target_width = self.make_even(width)
        self.target_height = self.make_even(height)

    def set_video_scale(self, scale):
        # Установка масштаба видео по высоте (0.05 - 1.0)
        if not 0.05 <= scale <= 1.0:
            print("Ошибка: Масштаб должен быть между 0.05 и 1.0")
            return
        self.video_scale = scale

    def set_video_position(self, x, y):
        # Установка позиции видео (0.0 - 1.0)
        if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0):
            print("Ошибка: Позиции должны быть между 0.0 и 1.0")
            return
        self.video_position = (x, y)

    def set_logo_scale(self, scale):
        # Установка масштаба логотипа (0.05 - 1.0)
        if not 0.05 <= scale <= 1.0:
            print("Ошибка: Масштаб должен быть между 0.05 и 1.0")
            return
        self.logo_scale = scale

    def process_video(self):
        # Масштабируем фон с сохранением исходного соотношения сторон
        bg = self.background.filter('scale', self.target_width, self.target_height, force_original_aspect_ratio='decrease')
        
        # Добавляем черные полосы, чтобы фон заполнил целевое разрешение (target_width x target_height), центрируем фон
        bg = bg.filter('pad', self.target_width, self.target_height, '(ow-iw)/2', '(oh-ih)/2', color='black')
        
        ''' Случай, если нужно растянуть фон без сохранения пропорций
        # Фон — растягиваем до 1920x1080
        bg = self.background.filter('scale', self.target_width, self.target_height, force_original_aspect_ratio='disable')
        '''
        # Устанавливаем соотношение сторон пикселей (SAR) равным 1:1
        bg = bg.filter('setsar', sar=1)

        # Масштабируем входящее видео по высоте
        video_height = self.make_even(self.target_height * self.video_scale)
        scaled_video = self.input_video.filter('scale', w=-1, h=video_height)

        # Вычисляем позицию видео
        video_x = f'({self.target_width}-w)*{self.video_position[0]}'
        video_y = f'({self.target_height}-h)*{self.video_position[1]}'

        # Накладываем видео на фон
        self.composite = ffmpeg.overlay(bg, scaled_video, x=video_x, y=video_y)

       

    def add_logo(self):
        # Добавление логотипа
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return
        # Масштабируем логотип и добавляем в правый нижний угол
        logo_w = self.make_even(self.target_width * self.logo_scale)
        scaled_logo = self.logo.filter('scale', logo_w, -1)
        self.composite = ffmpeg.overlay(self.composite, scaled_logo, x='W-w-20', y='H-h-20')

    def configure_export_params(self, vcodec='libx264', preset='medium', video_bitrate='4M'):
        # Настройка параметров экспорта
        return {
            'vcodec': vcodec, 'preset': preset, 'b:v': video_bitrate,
            'maxrate': video_bitrate, 'bufsize': video_bitrate,
            'acodec': 'aac', 'b:a': '192k', 'pix_fmt': 'yuv420p', 'movflags': '+faststart'
        }
        
    def add_text(self, text, position='N', font_name='fonts/Roboto-Regular.ttf',
                font_size=0.05, font_color='white', outline_width=None,
                outline_color=None, box_color=None):
        # Добавление текста на видео
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return

        if position not in ['N', 'S', 'E', 'W', 'C', 'NE', 'NW', 'SE', 'SW']:
            print("Ошибка: Неверная позиция текста")
            return

        # Параметры текста
        text_params = {
            'text': text, 'fontsize': int(self.target_height * font_size),
            'font': font_name, 'fontcolor': font_color
        }

        # Добавляем обводку и подложку если нужно
        if outline_width and outline_color:
            text_params.update({'borderw': outline_width, 'bordercolor': outline_color})
        if box_color:
            text_params.update({'box': '1', 'boxcolor': box_color, 'boxborderw': '5'})

        # Позиции текста
        margin = 50
        positions = {
            'C': ('(w-text_w)/2', 'h/2'), 'N': ('(w-text_w)/2', f'{margin}'),
            'S': ('(w-text_w)/2', f'h-text_h-{margin}'), 'E': (f'w-text_w-{margin}', 'h/2'),
            'W': (f'{margin}', 'h/2'), 'NE': (f'w-text_w-{margin}', f'{margin}'),
            'NW': (f'{margin}', f'{margin}'), 'SE': (f'w-text_w-{margin}', f'h-text_h-{margin}'),
            'SW': (f'{margin}', f'h-text_h-{margin}')
        }
        
        text_params['x'], text_params['y'] = positions[position]
        self.composite = self.composite.filter('drawtext', **text_params)

    def export(self, output_path=None):
        # Экспорт итогового видео
        if self.composite is None:
            print("Ошибка: Сначала нужно вызвать process_video()")
            return
            
        export_params = self.configure_export_params()
        output_path = output_path or self.output_path
        
        ffmpeg.output(self.composite, self.input_audio, output_path,
                     **export_params).overwrite_output().run()
        
        print(f"Видео готово: {output_path}")
        print(f"Разрешение: {self.target_width}x{self.target_height}")


# Пример использования
if __name__ == "__main__":
    # Создаем процессор видео
    processor = VideoProcessor(
        input_video_path='video.mp4',
        background_path='bg.jpg',
        logo_path='logo.png'
    )

    # Настраиваем параметры
    processor.set_resolution(1920, 1080)  # 1080p
    processor.set_video_scale(0.6)  # 60% от размера экрана
    processor.set_video_position(0.5, 0.5)  # центр экрана
    processor.set_logo_scale(0.2)  # 20% от размера экрана

    # Обрабатываем видео
    processor.process_video()

    # Добавляем текст
    processor.add_text(
        text="Название мероприятия",
        position='N',
        font_name='fonts/Roboto-Bold.ttf',
        font_size=0.05,
        font_color='white',
        outline_width=2,
        outline_color='black'
    )

    # Добавляем логотип
    processor.add_logo()

    # Экспортируем с выбранными параметрами
    processor.export()