import ffmpeg

# входные файлы
input_video = ffmpeg.input('video.mp4')
input_audio = ffmpeg.input('video.mp4')['a']  # получаем аудиодорожку
background = ffmpeg.input('bg.jpg')
logo = ffmpeg.input('logo.png')

# получаем информацию о размере видео
probe = ffmpeg.probe('video.mp4')
video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
width = int(video_info['width'])
height = int(video_info['height'])

# получаем размеры фона
bg_info = next(s for s in ffmpeg.probe('bg.jpg')['streams'] if s['codec_type'] == 'video')
bg_width = int(bg_info['width'])
bg_height = int(bg_info['height'])

# масштабируем фон под размер видео
scaled_bg = background.filter('scale', width, height)

# накладываем видео на фон
composite = ffmpeg.overlay(scaled_bg, input_video, x='(W-w)/2', y='(H-h)/2')

# добавляем текст
composite = ffmpeg.drawtext(
    composite,
    text='Название ролика',
    x='(w-text_w)/2',
    y=50,
    fontsize=70,
    fontcolor='white'
)

# масштабируем логотип
logo_width = int(width * 0.2)
scaled_logo = logo.filter('scale', logo_width, -1)  # сохраняем пропорции

# накладываем логотип
composite = ffmpeg.overlay(composite, scaled_logo, x='W-w-20', y='H-h-20')

# выводим с улучшенными параметрами качества и звуком
ffmpeg.output(composite, input_audio, 'output.mp4', 
             vcodec='libx264',
             crf=18,  # лучшее качество
             preset='medium',  
             acodec='aac',  # кодек для аудио
             audio_bitrate='192k'  # битрейт аудио
             ).overwrite_output().run()
