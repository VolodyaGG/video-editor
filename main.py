# Импорты для веб-приложения
from fastapi import FastAPI, Request, Form, File, UploadFile
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from starlette.background import BackgroundTask 
from video_processor import VideoProcessor  # наш класс для обработки видео
import os
import tempfile
import uuid

# Создаем веб-приложение
app = FastAPI()

# Создаем необходимые папки для работы приложения
os.makedirs("static", exist_ok=True)  # для CSS и других статических файлов
os.makedirs("templates", exist_ok=True)  # для HTML шаблонов
os.makedirs("previews", exist_ok=True)  # для предпросмотров видео

# Настройка обслуживания статических файлов и шаблонов
app.mount("/static", StaticFiles(directory="static"), name="static")  # CSS, JS, изображения
app.mount("/previews", StaticFiles(directory="previews"), name="previews")  # предпросмотры видео
templates = Jinja2Templates(directory="templates")  # HTML шаблоны

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, message: str = None, message_icon: str = None):
    # Главная страница - показываем форму для загрузки видео
    return templates.TemplateResponse("index.html", {
        "request": request,
        "message": message,  # сообщение об успехе/ошибке
        "message_icon": message_icon  # иконка для сообщения
    })


def cleanup_file(file_path: str):
    # Удаляем временный файл после отправки пользователю
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Ошибка при удалении файла {file_path}: {e}")

def cleanup_previews_folder():
    # Очищаем папку с предпросмотрами от старых файлов
    try:
        # Убеждаемся, что папка существует
        os.makedirs("previews", exist_ok=True)
        
        # Удаляем все файлы из папки previews
        if os.path.exists("previews"):
            for filename in os.listdir("previews"):
                file_path = os.path.join("previews", filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print(f"Удален файл предпросмотра: {filename}")
    except Exception as e:
        print(f"Ошибка при очистке папки previews: {e}")

@app.post("/process")
async def process_video(
    # Основные файлы для обработки
    video: UploadFile = File(...),  # загружаемое видео
    background: UploadFile = File(...),  # фоновое изображение
    logo: UploadFile = File(...),  # логотип
    
    # Настройки текста
    text: str = Form(default=""),  # текст для наложения
    font_name: str = Form(default="fonts/Roboto-Bold.ttf"),  # шрифт
    font_size: float = Form(default=0.05),  # размер шрифта (доля от высоты)
    font_color: str = Form(default="white"),  # цвет текста
    outline_width: int = Form(default=2),  # толщина контура
    outline_color: str = Form(default="black"),  # цвет контура
    box_color: str = Form(default=""),  # цвет подложки под текст
    
    # Настройки видео
    resolution: str = Form(default="1920x1080"),  # разрешение итогового видео
    video_scale: float = Form(default=0.6),  # размер видео на фоне
    logo_scale: float = Form(default=0.2),  # размер логотипа
    
    # Позиции элементов (0.0 = левый край, 1.0 = правый край)
    video_x: float = Form(default=0.5),  # позиция видео по X
    video_y: float = Form(default=0.5),  # позиция видео по Y
    logo_x: float = Form(default=0.9),  # позиция логотипа по X
    logo_y: float = Form(default=0.9),  # позиция логотипа по Y
    text_x: float = Form(default=0.5),  # позиция текста по X
    text_y: float = Form(default=0.1),  # позиция текста по Y
    
    # Настройки экспорта
    output_filename: str = Form(default="processed_video"),  # имя выходного файла
    codec: str = Form(default="libx264"),  # видеокодек
    preset: str = Form(default="medium"),  # скорость кодирования
    bitrate: str = Form(default="4M"),  # битрейт видео
    audio_bitrate: str = Form(default="192k")
):
    # Парсим разрешение видео (например, "1920x1080" -> 1920, 1080)
    width, height = map(int, resolution.split('x'))
    
    # Создаем уникальное имя файла для результата
    result_id = str(uuid.uuid4())[:8]  # короткий уникальный ID
    safe_filename = output_filename if output_filename else "processed_video"
    output_path = f"previews/{safe_filename}_{result_id}.mp4"
    
    # Создаем временную папку для обработки файлов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Сохраняем загруженные файлы во временную папку
        video_path = os.path.join(temp_dir, "video.mp4")
        bg_path = os.path.join(temp_dir, "background.jpg")
        logo_path = os.path.join(temp_dir, "logo.png")
        
        # Записываем загруженные файлы на диск
        with open(video_path, "wb") as f:
            f.write(await video.read())
        with open(bg_path, "wb") as f:
            f.write(await background.read())
        with open(logo_path, "wb") as f:
            f.write(await logo.read())
        
        # Создаем процессор видео с нашими файлами
        processor = VideoProcessor(video_path, bg_path, logo_path, output_path)
        
        # Настраиваем параметры обработки
        processor.set_resolution(width, height)  # размер итогового видео
        processor.set_video_scale(video_scale)  # размер основного видео на фоне
        processor.set_video_position(video_x, video_y)  # позиция основного видео
        processor.set_logo_scale(logo_scale)  # размер логотипа
        processor.set_encoding_params(codec, preset, bitrate, audio_bitrate)  # настройки кодирования
        
        # Обрабатываем видео (накладываем фон и основное видео)
        processor.process_video()
        
        # Добавляем текст на видео (если указан)
        if text:
            processor.add_text(
                text=text,  # сам текст
                position=(text_x, text_y),  # позиция текста
                font_name=font_name,  # шрифт
                font_size=font_size,  # размер шрифта
                font_color=font_color,  # цвет текста
                outline_width=outline_width if outline_width > 0 else None,  # толщина контура
                outline_color=outline_color if outline_width > 0 else None,  # цвет контура
                box_color=box_color if box_color else None,  # цвет подложки
            )
        
        # Добавляем логотип на видео
        processor.add_logo(position=(logo_x, logo_y))
        
        # Создаем итоговое видео
        processor.export()
    
    # Настраиваем удаление файла после отправки пользователю
    cleanup_task = BackgroundTask(cleanup_file, output_path)
    
    # Отправляем готовое видео пользователю
    return FileResponse(
        output_path, 
        filename=f"{safe_filename}.mp4",  # имя файла для скачивания
        background=cleanup_task  # удаляем файл после отправки
    )


@app.post("/preview")
async def preview_video(
    # Те же параметры что и в /process, но создаем короткий предпросмотр
    video: UploadFile = File(...),  # загружаемое видео
    background: UploadFile = File(...),  # фоновое изображение
    logo: UploadFile = File(...),  # логотип
    text: str = Form(default=""),  # текст для наложения
    font_name: str = Form(default="fonts/Roboto-Bold.ttf"),  # шрифт
    font_size: float = Form(default=0.05),  # размер шрифта
    font_color: str = Form(default="white"),  # цвет текста
    outline_width: int = Form(default=2),  # толщина контура
    outline_color: str = Form(default="black"),  # цвет контура
    box_color: str = Form(default=""),  # цвет подложки
    resolution: str = Form(default="1920x1080"),  # разрешение
    video_scale: float = Form(default=0.6),  # размер видео
    logo_scale: float = Form(default=0.2),  # размер логотипа
    video_x: float = Form(default=0.5),  # позиция видео X
    video_y: float = Form(default=0.5),  # позиция видео Y
    logo_x: float = Form(default=0.9),  # позиция логотипа X
    logo_y: float = Form(default=0.9),  # позиция логотипа Y
    text_x: float = Form(default=0.5),  # позиция текста X
    text_y: float = Form(default=0.1),  # позиция текста Y
    codec: str = Form(default="libx264"),  # видеокодек
    preset: str = Form(default="medium"),  # скорость кодирования
    bitrate: str = Form(default="4M"),  # битрейт видео
    audio_bitrate: str = Form(default="192k")  # битрейт аудио
):
    # Очищаем папку с предпросмотрами перед созданием нового
    cleanup_previews_folder()
    
    # Парсим разрешение видео
    width, height = map(int, resolution.split('x'))
    # Создаем уникальное имя для предпросмотра
    preview_id = str(uuid.uuid4())[:8]
    preview_path = f"previews/preview_{preview_id}.mp4"
    
    # Создаем временную папку для обработки файлов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Сохраняем загруженные файлы во временную папку
        video_path = os.path.join(temp_dir, "video.mp4")
        bg_path = os.path.join(temp_dir, "background.jpg")
        logo_path = os.path.join(temp_dir, "logo.png")
        
        # Записываем загруженные файлы на диск
        with open(video_path, "wb") as f:
            f.write(await video.read())
        with open(bg_path, "wb") as f:
            f.write(await background.read())
        with open(logo_path, "wb") as f:
            f.write(await logo.read())
        
        # Создаем процессор видео для предпросмотра
        processor = VideoProcessor(video_path, bg_path, logo_path, preview_path)
        
        # Настраиваем параметры (те же что и в /process)
        processor.set_resolution(width, height)
        processor.set_video_scale(video_scale)
        processor.set_video_position(video_x, video_y)
        processor.set_logo_scale(logo_scale)
        processor.set_encoding_params(codec, preset, bitrate, audio_bitrate)
        
        # Обрабатываем видео
        processor.process_video()
        
        
        # Добавляем текст на видео (если указан)
        if text:
            processor.add_text(
                text=text,  # сам текст
                position=(text_x, text_y),  # позиция текста
                font_name=font_name,  # шрифт
                font_size=font_size,  # размер шрифта
                font_color=font_color,  # цвет текста
                outline_width=outline_width if outline_width > 0 else None,  # толщина контура
                outline_color=outline_color if outline_width > 0 else None,  # цвет контура
                box_color=box_color if box_color else None,  # цвет подложки
            )
        
        # Добавляем логотип на видео
        processor.add_logo(position=(logo_x, logo_y))
        
        # Создаем короткий предпросмотр (5 секунд)
        processor.export_preview(duration=5)
        
        # Возвращаем ссылку на предпросмотр
        return {"preview_url": f"/previews/preview_{preview_id}.mp4", "message": "Предпросмотр готов!", "message_icon": "✅"}
    
if __name__ == "__main__":
    # Запускаем веб-сервер для обработки видео
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)  # запуск на localhost:8080