"""
Интеграционное тестирование приложения
"""

import sys
import logging
from pathlib import Path
import numpy as np

# Добавить текущую папку в path
sys.path.insert(0, str(Path(__file__).parent))

from config import APP_NAME, APP_VERSION, LOG_FILE, LOG_LEVEL, LOG_FORMAT
from database import DatabaseManager
from vision import VideoProcessor
from utils import NotificationManager, AudioManager, Camera

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def test_full_workflow():
    """Тестировать полный рабочий процесс"""
    print("\n" + "="*60)
    print("ИНТЕГРАЦИОННОЕ ТЕСТИРОВАНИЕ")
    print("="*60)
    
    try:
        # Шаг 1: Инициализация БД
        print("\n[1/8] Инициализация БД...")
        db = DatabaseManager()
        print("✅ БД инициализирована")
        
        # Шаг 2: Создание пользователя
        print("\n[2/8] Создание пользователя...")
        user = db.create_user("teacher_test", "password123")
        if not user:
            user = db.get_user_by_username("teacher_test")
        print(f"✅ Пользователь создан: {user.username} (ID: {user.id})")
        
        # Шаг 3: Сохранение конфигурации класса
        print("\n[3/8] Сохранение конфигурации класса...")
        config = db.save_class_config(user.id, 5, 6, "")
        print(f"✅ Конфигурация сохранена: {config.rows}x{config.columns}")
        
        # Шаг 4: Создание урока
        print("\n[4/8] Создание урока...")
        lesson = db.create_lesson(user.id)
        print(f"✅ Урок создан (ID: {lesson.id})")
        
        # Шаг 5: Инициализация компьютерного зрения
        print("\n[5/8] Инициализация компьютерного зрения...")
        processor = VideoProcessor()
        print("✅ Процессор видео инициализирован")
        
        # Шаг 6: Обработка тестового кадра
        print("\n[6/8] Обработка тестового кадра...")
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[100:300, 150:350] = [100, 150, 200]
        
        result = processor.process_frame(frame)
        print(f"✅ Кадр обработан: {len(result.tracked_persons)} людей")
        
        # Шаг 7: Добавление уведомлений
        print("\n[7/8] Добавление уведомлений...")
        notification = db.add_notification(lesson.id, 1, 1, "rest")
        print(f"✅ Уведомление добавлено (ID: {notification.id})")
        
        # Шаг 8: Завершение урока
        print("\n[8/8] Завершение урока...")
        db.end_lesson(lesson.id)
        print("✅ Урок завершен")
        
        # Получить статистику
        print("\n" + "="*60)
        print("СТАТИСТИКА УРОКА")
        print("="*60)
        
        lesson = db.get_lesson(lesson.id)
        notifications = db.get_lesson_notifications(lesson.id)
        
        print(f"\nДата начала: {lesson.start_time}")
        print(f"Дата окончания: {lesson.end_time}")
        print(f"Всего отвлечений: {lesson.total_distractions}")
        print(f"Отдых: {lesson.rest_count}")
        print(f"Отвлечение: {lesson.distraction_count}")
        print(f"Уведомлений: {len(notifications)}")
        
        print("\n" + "="*60)
        print("✅ ИНТЕГРАЦИОННОЕ ТЕСТИРОВАНИЕ ПРОЙДЕНО УСПЕШНО!")
        print("="*60)
        
        processor.close()
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при интеграционном тестировании: {e}", exc_info=True)
        print(f"\n❌ Ошибка: {e}")
        return False


def test_notification_system():
    """Тестировать систему уведомлений"""
    print("\n" + "="*60)
    print("ТЕСТИРОВАНИЕ СИСТЕМЫ УВЕДОМЛЕНИЙ")
    print("="*60)
    
    try:
        # Инициализировать менеджеры
        notification_manager = NotificationManager()
        audio_manager = AudioManager()
        
        print("\n✅ Менеджеры инициализированы")
        
        # Добавить уведомления
        print("\nДобавление уведомлений...")
        
        for i in range(3):
            success = notification_manager.add_notification(i // 6 + 1, i % 6 + 1, "rest")
            if success:
                print(f"✅ Уведомление {i+1} добавлено")
        
        # Получить уведомления
        notifications = notification_manager.get_all_notifications()
        print(f"\n✅ Получено {len(notifications)} уведомлений")
        
        for notif in notifications:
            print(f"   - {notif}")
        
        print("\n" + "="*60)
        print("✅ ТЕСТИРОВАНИЕ СИСТЕМЫ УВЕДОМЛЕНИЙ ПРОЙДЕНО!")
        print("="*60)
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка при тестировании системы уведомлений: {e}", exc_info=True)
        print(f"\n❌ Ошибка: {e}")
        return False


def main():
    """Главная функция тестирования"""
    print(f"\n{'='*60}")
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"Интеграционное тестирование")
    print(f"{'='*60}")
    
    results = []
    
    # Тест полного рабочего процесса
    results.append(("Полный рабочий процесс", test_full_workflow()))
    
    # Тест системы уведомлений
    results.append(("Система уведомлений", test_notification_system()))
    
    # Вывести результаты
    print("\n" + "="*60)
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ ПРОЙДЕН" if result else "❌ НЕ ПРОЙДЕН"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "="*60)
    print(f"Всего: {passed + failed} | Пройдено: {passed} | Не пройдено: {failed}")
    print("="*60)
    
    if failed == 0:
        print("\n✅ ВСЕ ИНТЕГРАЦИОННЫЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("Приложение готово к использованию.")
        return True
    else:
        print(f"\n❌ {failed} тестов не пройдено")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
