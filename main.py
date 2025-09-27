import ffmpeg

# Функция для четных размеров (требование x264)
def make_even(num):
    return int(num) - (int(num) % 2)

def input_percent(name_of_layer): 
    percents = int(input(f'Введите размер слоя "{name_of_layer}" в процентах от выбранного итогового разрешения (например, 60 для 60%): '))
    if percents < 5:
        print("Размер должен быть не менее 5%")
        return input_percent(name_of_layer)
    elif percents > 100:
        print("Размер не должен превышать 100%")
        return input_percent(name_of_layer)
    return percents / 100.0

def input_resolution():
    # Разрешения для трансляций
    resolutions = {
        "720p": (1280, 720),
        "1080p": (1920, 1080), 
        "1440p": (2560, 1440),
        "4K": (3840, 2160)
    }

    resolution = input("Введите целевое разрешение (720p, 1080p, 1440p, 4K): ")
    if resolution not in resolutions:
        print("Неверное разрешение. Пожалуйста, выберите из: 720p, 1080p, 1440p, 4K.")
        return input_resolution()
    return resolutions[resolution]


def input_event_title():
    title = input("Введите название мероприятия: ")
    # Здесь будет обработка текст: например размер, шрифт, положение
    return title

# Параметры от пользователя

event_title = input_event_title()
video_scale = input_percent("видео")  # Размер видео в процентах

video_x_percent = 0.5  # Позиция видео по X 
video_y_percent = 0.5  # Позиция видео по Y 

logo_scale = input_percent("логотип")  # Размер логотипа в процентах

# Входные файлы
input_video = ffmpeg.input('inputsanya.mp4')
input_audio = ffmpeg.input('inputsanya.mp4')['a']
background = ffmpeg.input('bg.jpg')
logo = ffmpeg.input('logo.png')

# Целевое разрешение трансляции
target_width, target_height = input_resolution()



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

def add_text(text):
    """
    Добавляет текст на видео с настраиваемыми параметрами
    position: 'center', 'top', 'bottom', 'custom'
    font_scale: размер шрифта относительно высоты видео (0.05 = 5%)
    font_name: путь к файлу шрифта (опционально)
    """
    # Доступные шрифты
    fonts = {
        'roboto': 'fonts/Roboto-Regular.ttf',
        'roboto-bold': 'fonts/Roboto-Bold.ttf',
        'montserrat': 'fonts/Montserrat-Regular.ttf',
        'montserrat-bold': 'fonts/Montserrat-Bold.ttf',
        'oswald': 'fonts/Oswald-Regular.ttf',
        'oswald-bold': 'fonts/Oswald-Bold.ttf'
    }
    # Настройки текста
    print("Настройка текста:")
    position = input("Выберите позицию текста (center/top/bottom/custom): ").lower()
    font_size = float(input("Введите размер шрифта в процентах от высоты видео (например, 5 для 5%): ")) / 100
    print("Доступные шрифты:", ", ".join(fonts.keys()))
    
    while True:
        font_choice = input("Выберите шрифт из списка: ").lower()
        if font_choice in fonts:
            font_name = fonts[font_choice]
            break
        print("Неверный шрифт. Пожалуйста, выберите из списка.")

    # Спрашиваем позицию, если не задана
    if position == 'custom':
        x_pos = input("Введите X координату текста (в пикселях или 'center'): ")
        y_pos = input("Введите Y координату текста (в пикселях): ")
        x = '(w-text_w)/2' if x_pos == 'center' else x_pos
        y = y_pos
    else:
        positions = {
            'center': ('(w-text_w)/2', 'h/2'),
            'top': ('(w-text_w)/2', '50'),
            'bottom': ('(w-text_w)/2', 'h-100')
        }
        x, y = positions.get(position, positions['center'])

    # Базовые параметры текста
    text_params = {
        'text': text,
        'x': x,
        'y': y,
        'fontsize': int(target_height * font_size),
        'fontcolor': 'white',
        'borderw': 2,
        'bordercolor': 'black'
    }

    # Добавляем шрифт, если указан
    if font_name:
        text_params['font'] = font_name

    return composite.filter('drawtext', **text_params)



# Добавляем название мероприятия
composite = add_text(event_title)

# Спрашиваем, нужен ли дополнительный текст
while input("\nДобавить еще текст? (y/n): ").lower() == 'y':
    additional_text = input("Введите текст: ")
    composite = add_text(additional_text)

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
ffmpeg.output(composite, input_audio, f'stream_output.mp4', 
             **export_params).overwrite_output().run()

print(f"Видео для трансляции готово: stream_output.mp4")
print(f"Разрешение: {target_width}x{target_height}")
print(f"Размер видео-окна: {video_width}x{video_height}")