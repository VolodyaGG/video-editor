# Создание фона для трансляции

Веб-приложение для наложения видео на фон с добавлением логотипа и текста. Идеально подходит для создания красивых видео для стриминга и презентаций.

## Возможности

- Наложение видео на кастомный фон
- Добавление логотипа с настройкой позиции и размера
- Наложение текста с выбором шрифта, цвета и стилей
- Предпросмотр на 5 секунд перед полной обработкой
- Гибкие настройки кодирования и качества
- Поддержка различных разрешений (HD, Full HD, 2K, 4K)

# Информация о выбранных решениях и роли нейросети

## Выбранные решения и причины
- **FastAPI для бэкенда** — лёгкий и быстрый фреймворк, удобен для создания REST API и интеграции с FFmpeg.  
- **FFmpeg для обработки видео** — универсальный инструмент, поддерживающий все популярные кодеки и форматы, позволяет реализовать наложение видео, изображений и текста.  
- **HTML + CSS (шаблоны + static)** — для простого веб-интерфейса без лишних зависимостей.  
- **Ограничение ресурсов в docker-compose** — для контроля потребления памяти и CPU при работе с тяжёлыми видео.  

---

# Создание фона для трансляции

Веб-приложение для наложения видео на фон с добавлением логотипа и текста. Идеально подходит для создания красивых видео для стриминга и презентаций.

## Возможности

- Наложение видео на кастомный фон
- Добавление логотипа с настройкой позиции и размера
- Наложение текста с выбором шрифта, цвета и стилей
- Предпросмотр на 5 секунд перед полной обработкой
- Гибкие настройки кодирования и качества
- Поддержка различных разрешений (HD, Full HD, 2K, 4K)

## Требования

### Для локального запуска:
- Python 3.8+
- FFmpeg

### Для запуска в Docker:
- Docker
- Docker Compose

## Установка и запуск

### 1. Локальный запуск

#### Windows

```powershell
# Установите Python с https://www.python.org/downloads/

# Установите FFmpeg
# Скачайте с https://www.gyan.dev/ffmpeg/builds/
# Распакуйте и добавьте в PATH

# Клонируйте репозиторий
git clone https://git.miem.hse.ru/kg25-26/valaptev.git
cd video-processor

# Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
python main.py


## Требования

### Для локального запуска:
- Python 3.8+
- FFmpeg

### Для запуска в Docker:
- Docker
- Docker Compose

## Установка и запуск

### 1. Локальный запуск

#### Windows

```powershell
# Установите Python с https://www.python.org/downloads/

# Установите FFmpeg
# Скачайте с https://www.gyan.dev/ffmpeg/builds/
# Распакуйте и добавьте в PATH

# Клонируйте репозиторий
git clone https://git.miem.hse.ru/kg25-26/valaptev.git
cd video-processor

# Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
python main.py
```

#### macOS

```bash
# Установите Homebrew если его нет
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Установите Python и FFmpeg
brew install python ffmpeg

# Клонируйте репозиторий
git clone https://git.miem.hse.ru/kg25-26/valaptev.git
cd video-processor

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
python3 main.py
```

#### Linux (Ubuntu/Debian)

```bash
# Обновите систему и установите зависимости
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg

# Клонируйте репозиторий
git clone https://git.miem.hse.ru/kg25-26/valaptev.git
cd video-processor

# Создайте виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
python3 main.py
```

### 2. Запуск в Docker

#### Все платформы (Windows, macOS, Linux)

```bash
# Убедитесь, что Docker и Docker Compose установлены
docker --version
docker-compose --version

# Клонируйте репозиторий
git clone https://git.miem.hse.ru/kg25-26/valaptev.git
cd video-processor

# Соберите и запустите контейнер
docker-compose up --build

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down
```

#### Установка Docker

**Windows:**
- Скачайте Docker Desktop: https://www.docker.com/products/docker-desktop/
- Запустите установщик и следуйте инструкциям

**macOS:**
- Скачайте Docker Desktop: https://www.docker.com/products/docker-desktop/
- Перетащите Docker.app в Applications

**Linux (Ubuntu/Debian):**
```bash
# Установите Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Установите Docker Compose
sudo apt install docker-compose

# Добавьте пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker
```

## Использование

1. Откройте браузер и перейдите на `http://localhost:8080`
2. Загрузите:
   - Исходное видео
   - Фоновое изображение
   - Логотип (PNG с прозрачностью)
3. Настройте параметры:
   - Текст и его стиль
   - Размеры и позиции элементов
   - Разрешение и параметры кодирования
4. Нажмите "Предпросмотр (5 сек)" для проверки
5. Нажмите "Обработать полное видео" для финального рендера
6. Видео автоматически скачается в папку "Загрузки"

## Структура проекта

```
video-processor/
├── main.py                 # Основное FastAPI приложение
├── video_processor.py      # Класс для обработки видео
├── requirements.txt        # Python зависимости
├── Dockerfile             # Конфигурация Docker образа
├── docker-compose.yml     # Конфигурация Docker Compose
├── static/
│   └── style.css         # Стили интерфейса
├── templates/
│   └── index.html        # HTML интерфейс
├── fonts/                # Шрифты 
└── previews/             # Временные предпросмотры
```

## Настройки

### Ограничение ресурсов (docker-compose.yml)

```yaml
mem_limit: 8g          # Максимум памяти
cpus: 2.0              # Максимум CPU ядер
mem_reservation: 1g    # Резервирование памяти
```

### Порт (docker-compose.yml)

```yaml
ports:
  - "8080:8080"  # Измените первое число для другого порта
```

## Устранение неполадок

### Проблема: FFmpeg не найден (локальный запуск)

**Windows:** Убедитесь, что FFmpeg добавлен в PATH  
**macOS/Linux:** Установите через пакетный менеджер

### Проблема: Ошибка прав доступа в Docker

```bash
# Пересоберите образ
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Проблема: Шрифты не работают

- Убедитесь, что файлы шрифтов находятся в папке `fonts/`
- Проверьте названия файлов в `index.html`
- Используйте системные шрифты или скачайте:
  - Roboto: https://fonts.google.com/specimen/Roboto
  - Montserrat: https://fonts.google.com/specimen/Montserrat
  - Oswald: https://fonts.google.com/specimen/Oswald

## Поддерживаемые форматы

### Видео
- MP4, MOV, AVI, MKV и другие форматы, поддерживаемые FFmpeg

### Изображения
- PNG, JPEG, JPG

### Выходной формат
- MP4 (H.264/H.265/VP9/AV1)

## Производительность

Время обработки зависит от:
- Длительности видео
- Разрешения
- Выбранного кодека и пресета
- Мощности системы

**Приблизительное время:**
- 3 минуты Full HD видео на medium пресете: ~2-5 минут
- Предпросмотр 5 секунд: ~10-30 секунд

## Роль нейросети
Нейросеть была использована для быстрого изучения FFmpeg и FastAPI, а также для создания HTML+CSS конфигурации и документации README.md для всех систем.
