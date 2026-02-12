"""
Конфигурация приложения ClassMonitor AI
"""

import os
from pathlib import Path

# Основные параметры приложения
APP_NAME = "ClassMonitor AI"
APP_VERSION = "1.0.0"
APP_AUTHOR = "ClassMonitor Team"

# Пути
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
SOUNDS_DIR = ASSETS_DIR / "sounds"
ICONS_DIR = ASSETS_DIR / "icons"
STYLES_DIR = ASSETS_DIR / "styles"
DOCS_DIR = BASE_DIR / "docs"

# База данных
DB_PATH = DATA_DIR / "classmonitor.db"
DB_TIMEOUT = 30

# Параметры видео
VIDEO_FPS = 30
VIDEO_FRAME_SKIP = 2  # Обрабатывать каждый 2-й кадр
VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720

# Параметры детекции (YOLOv8)
YOLO_MODEL = "yolov8n.pt"  # nano модель
YOLO_CONFIDENCE = 0.5
YOLO_IOU = 0.45

# Параметры анализа поз (MediaPipe)
POSE_CONFIDENCE = 0.5
POSE_TRACKING_CONFIDENCE = 0.5

# Параметры поведения
REST_DETECTION_TIME = 10  # секунд
REST_HEAD_THRESHOLD = 0.3  # относительная высота головы
DISTRACTION_ANGLE_THRESHOLD = 45  # градусы

# Параметры уведомлений
NOTIFICATION_COOLDOWN = 5  # секунд между одинаковыми уведомлениями
NOTIFICATION_HISTORY_SIZE = 50

# Параметры производительности
MAX_PEOPLE = 30
PROCESSING_TIMEOUT = 5000  # миллисекунды
LOG_FILE = BASE_DIR / "app.log"

# Параметры GUI
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
THEME = "dark"  # dark или light

# Цвета для индикации состояния
COLORS = {
    "active": (0, 255, 0),      # Зеленый - активен
    "distraction": (255, 255, 0),  # Желтый - отвлекается
    "rest": (255, 0, 0),        # Красный - отдыхает
    "empty": (128, 128, 128),   # Серый - пусто
}

# Звуки
ALERT_SOUND = SOUNDS_DIR / "alert.wav"

# Параметры безопасности
PASSWORD_MIN_LENGTH = 6
PASSWORD_HASH_ROUNDS = 12

# Параметры логирования
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Создать необходимые директории
for directory in [DATA_DIR, ASSETS_DIR, SOUNDS_DIR, ICONS_DIR, STYLES_DIR, DOCS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
