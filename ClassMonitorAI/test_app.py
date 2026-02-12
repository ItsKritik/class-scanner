"""
Тестирование приложения без GUI
"""

import sys
import logging
from pathlib import Path

# Добавить текущую папку в path
sys.path.insert(0, str(Path(__file__).parent))

from config import APP_NAME, APP_VERSION, LOG_FILE, LOG_LEVEL, LOG_FORMAT
from database import DatabaseManager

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


def test_database():
    """Тестировать БД"""
    print("\n" + "="*50)
    print("ТЕСТ 1: Инициализация БД")
    print("="*50)
    
    db = DatabaseManager()
    print("✅ БД инициализирована успешно")
    
    # Тест 2: Создание пользователя
    print("\n" + "="*50)
    print("ТЕСТ 2: Создание пользователя")
    print("="*50)
    
    user = db.create_user("testuser", "password123")
    if user:
        print(f"✅ Пользователь создан: {user.username} (ID: {user.id})")
    else:
        print("❌ Ошибка при создании пользователя")
        return False
    
    # Тест 3: Проверка пароля
    print("\n" + "="*50)
    print("ТЕСТ 3: Проверка пароля")
    print("="*50)
    
    if db.verify_password("testuser", "password123"):
        print("✅ Пароль верный")
    else:
        print("❌ Пароль неверный")
        return False
    
    # Тест 4: Неверный пароль
    print("\n" + "="*50)
    print("ТЕСТ 4: Проверка неверного пароля")
    print("="*50)
    
    if not db.verify_password("testuser", "wrongpassword"):
        print("✅ Неверный пароль отклонен")
    else:
        print("❌ Неверный пароль принят")
        return False
    
    # Тест 5: Получение пользователя
    print("\n" + "="*50)
    print("ТЕСТ 5: Получение пользователя по имени")
    print("="*50)
    
    user = db.get_user_by_username("testuser")
    if user:
        print(f"✅ Пользователь найден: {user.username}")
    else:
        print("❌ Пользователь не найден")
        return False
    
    # Тест 6: Сохранение конфигурации класса
    print("\n" + "="*50)
    print("ТЕСТ 6: Сохранение конфигурации класса")
    print("="*50)
    
    config = db.save_class_config(user.id, 5, 6, "")
    if config:
        print(f"✅ Конфигурация сохранена: {config.rows}x{config.columns}")
    else:
        print("❌ Ошибка при сохранении конфигурации")
        return False
    
    # Тест 7: Получение конфигурации класса
    print("\n" + "="*50)
    print("ТЕСТ 7: Получение конфигурации класса")
    print("="*50)
    
    config = db.get_class_config(user.id)
    if config:
        print(f"✅ Конфигурация получена: {config.rows}x{config.columns}")
    else:
        print("❌ Конфигурация не найдена")
        return False
    
    # Тест 8: Создание урока
    print("\n" + "="*50)
    print("ТЕСТ 8: Создание урока")
    print("="*50)
    
    lesson = db.create_lesson(user.id)
    if lesson:
        print(f"✅ Урок создан (ID: {lesson.id})")
    else:
        print("❌ Ошибка при создании урока")
        return False
    
    # Тест 9: Завершение урока
    print("\n" + "="*50)
    print("ТЕСТ 9: Завершение урока")
    print("="*50)
    
    if db.end_lesson(lesson.id):
        print(f"✅ Урок завершен")
    else:
        print("❌ Ошибка при завершении урока")
        return False
    
    # Тест 10: Добавление уведомления
    print("\n" + "="*50)
    print("ТЕСТ 10: Добавление уведомления")
    print("="*50)
    
    notification = db.add_notification(lesson.id, 1, 1, "rest")
    if notification:
        print(f"✅ Уведомление добавлено (ID: {notification.id})")
    else:
        print("❌ Ошибка при добавлении уведомления")
        return False
    
    # Тест 11: Получение уведомлений урока
    print("\n" + "="*50)
    print("ТЕСТ 11: Получение уведомлений урока")
    print("="*50)
    
    notifications = db.get_lesson_notifications(lesson.id)
    if notifications:
        print(f"✅ Получено {len(notifications)} уведомлений")
    else:
        print("❌ Уведомления не найдены")
        return False
    
    # Тест 12: Получение уроков пользователя
    print("\n" + "="*50)
    print("ТЕСТ 12: Получение уроков пользователя")
    print("="*50)
    
    lessons = db.get_user_lessons(user.id)
    if lessons:
        print(f"✅ Получено {len(lessons)} уроков")
    else:
        print("❌ Уроки не найдены")
        return False
    
    return True


def test_notifications():
    """Тестировать менеджер уведомлений"""
    print("\n" + "="*50)
    print("ТЕСТ 13: Менеджер уведомлений")
    print("="*50)
    
    from utils import NotificationManager
    
    nm = NotificationManager()
    
    # Добавить уведомление
    if nm.add_notification(1, 1, "rest"):
        print("✅ Уведомление добавлено")
    else:
        print("❌ Ошибка при добавлении уведомления")
        return False
    
    # Получить уведомления
    notifications = nm.get_all_notifications()
    if notifications:
        print(f"✅ Получено {len(notifications)} уведомлений")
        for notif in notifications:
            print(f"   - {notif}")
    else:
        print("❌ Уведомления не найдены")
        return False
    
    return True


def main():
    """Главная функция тестирования"""
    print(f"\n{'='*50}")
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"Тестирование приложения")
    print(f"{'='*50}")
    
    try:
        # Тестировать БД
        if not test_database():
            print("\n❌ Тесты БД не пройдены")
            return False
        
        # Тестировать уведомления
        if not test_notifications():
            print("\n❌ Тесты уведомлений не пройдены")
            return False
        
        print("\n" + "="*50)
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("="*50)
        print("\nПриложение готово к использованию.")
        print("Для запуска GUI используйте: python main.py")
        
        return True
        
    except Exception as e:
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        print(f"\n❌ Критическая ошибка: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
