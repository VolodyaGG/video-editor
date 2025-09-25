import ffmpeg

# Разрешения для трансляций
resolutions = {
    "720p": (1280, 720),
    "1080p": (1920, 1080), 
    "1440p": (2560, 1440),
    "4K": (3840, 2160)
}

# Параметры от пользователя
target_resolution = input("Введите целевое разрешение (720p, 1080p, 1440p, 4K): ")
event_title = input("Введите название мероприятия: ")
video_scale = float(input("Введите размер видео в процентах от экрана (например, 0.6 для 60%): "))

video_x_percent = 0.5  # Позиция видео по X 
video_y_percent = 0.5  # Позиция видео по Y 

logo_scale = float(input("Введите размер логотипа в процентах от ширины экрана (например, 0.15 для 15%): "))

# Входные файлы
input_video = ffmpeg.input('video.mp4')
input_audio = ffmpeg.input('video.mp4')['a']
background = ffmpeg.input('bg.jpg')
logo = ffmpeg.input('logo.png')

# Целевое разрешение трансляции
target_width, target_height = resolutions[target_resolution]

# Функция для четных размеров (требование x264)
def make_even(num):
    return int(num) - (int(num) % 2)

# Масштабируем фон под целевое разрешение
scaled_background = background.filter('scale', target_width, target_height)

# Вычисляем размеры видео с сохранением пропорций
video_width = make_even(target_width * video_scale)
video_height = make_even(target_height * video_scale)

# Масштабируем видео
scaled_video = input_video.filter('scale', video_width, video_height)

# Вычисляем позицию видео
video_x = int((target_width - video_width) * video_x_percent)
video_y = int((target_height - video_height) * video_y_percent)

# Накладываем видео на фон
composite = ffmpeg.overlay(scaled_background, scaled_video, x=video_x, y=video_y)

# Добавляем название мероприятия
composite = composite.filter('drawtext',
    text=event_title,
    x='(w-text_w)/2',  # По центру по горизонтали
    y=50,  # Отступ сверху
    fontsize=int(target_height * 0.05),  # Размер шрифта относительно экрана
    fontcolor='white',
    borderw=2,  # Контур для читаемости
    bordercolor='black'
)

# Масштабируем и размещаем логотип
logo_width = make_even(target_width * logo_scale)
scaled_logo = logo.filter('scale', logo_width, -1)  # Сохраняем пропорции

# Логотип в правом нижнем углу
composite = ffmpeg.overlay(composite, scaled_logo, 
                          x='W-w-20',  # Отступ справа
                          y='H-h-20')  # Отступ снизу

# Параметры экспорта для трансляций
export_params = {
    'vcodec': 'libx264',
    'preset': 'medium',  # Выбор пресета
    'crf': 20,  # Выбор качества 
    'acodec': 'aac',
    'audio_bitrate': '192k',
    'pix_fmt': 'yuv420p',  # Формат хранения цвета
    'movflags': '+faststart'  # Быстрая загрузка
}

# Экспорт итогового видео
ffmpeg.output(composite, input_audio, f'stream_output_{target_resolution}.mp4', 
             **export_params).overwrite_output().run()

print(f"Видео для трансляции готово: stream_output_{target_resolution}.mp4")
print(f"Разрешение: {target_width}x{target_height}")
print(f"Размер видео-окна: {video_width}x{video_height}")