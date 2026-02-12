"""
ClassMonitor AI - Система мониторинга активности учащихся
Главная точка входа приложения
"""

import sys
import logging
from pathlib import Path

from PyQt5.QtWidgets import QApplication

from config import APP_NAME, APP_VERSION, LOG_FILE, LOG_LEVEL, LOG_FORMAT
from gui import LoginWindow
from gui.monitoring_window import MonitoringWindow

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


class Application:
    """Главное приложение"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.login_window = None
        self.monitoring_window = None
        
        logger.info(f"Запуск {APP_NAME} v{APP_VERSION}")
        
    def run(self):
        """Запустить приложение"""
        self.show_login()
        sys.exit(self.app.exec_())
    
    def show_login(self):
        """Показать окно входа"""
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.on_login_successful)
        self.login_window.show()
    
    def on_login_successful(self, user_id: int):
        """Обработать успешный вход"""
        logger.info(f"Пользователь {user_id} успешно вошел")
        
        # Скрыть окно входа
        self.login_window.hide()
        
        # Показать окно мониторинга
        self.monitoring_window = MonitoringWindow(user_id)
        self.monitoring_window.logout_requested.connect(self.on_logout)
        self.monitoring_window.show()
    
    def on_logout(self):
        """Обработать выход"""
        logger.info("Пользователь вышел из системы")
        
        # Закрыть окно мониторинга
        self.monitoring_window.close()
        
        # Показать окно входа
        self.show_login()


def main():
    """Главная функция"""
    try:
        app = Application()
        app.run()
    except Exception as e:
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
