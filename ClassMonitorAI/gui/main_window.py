"""
Главное окно приложения
"""

import logging
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QGridLayout, QFrame
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QColor

from config import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from database import DatabaseManager

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    logout_requested = pyqtSignal()
    
    def __init__(self, user_id: int):
        super().__init__()
        self.user_id = user_id
        self.db = DatabaseManager()
        self.current_lesson = None
        self.lesson_timer = None
        
        self.init_ui()
        self.load_user_config()
        
    def init_ui(self):
        """Инициализировать интерфейс"""
        self.setWindowTitle("ClassMonitor AI - Мониторинг")
        self.setGeometry(50, 50, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # Панель управления
        control_panel = self._create_control_panel()
        main_layout.addWidget(control_panel)
        
        # Основной контент
        content_layout = QHBoxLayout()
        
        # Левая часть - схема класса
        left_panel = self._create_class_grid()
        content_layout.addWidget(left_panel, 2)
        
        # Правая часть - статистика и уведомления
        right_panel = self._create_right_panel()
        content_layout.addWidget(right_panel, 1)
        
        main_layout.addLayout(content_layout)
        
        # Статус бар
        status_layout = QHBoxLayout()
        self.status_label = QLabel("Готово")
        status_layout.addWidget(self.status_label)
        main_layout.addLayout(status_layout)
        
        central_widget.setLayout(main_layout)
        
    def _create_control_panel(self):
        """Создать панель управления"""
        panel = QFrame()
        layout = QHBoxLayout()
        layout.setSpacing(10)
        
        # Кнопка начала урока
        self.start_lesson_btn = QPushButton("Начать урок")
        self.start_lesson_btn.clicked.connect(self._start_lesson)
        layout.addWidget(self.start_lesson_btn)
        
        # Кнопка завершения урока
        self.end_lesson_btn = QPushButton("Завершить урок")
        self.end_lesson_btn.clicked.connect(self._end_lesson)
        self.end_lesson_btn.setEnabled(False)
        layout.addWidget(self.end_lesson_btn)
        
        layout.addSpacing(20)
        
        # Кнопка настроек
        settings_btn = QPushButton("Настройки")
        settings_btn.clicked.connect(self._open_settings)
        layout.addWidget(settings_btn)
        
        # Кнопка статистики
        stats_btn = QPushButton("Статистика")
        stats_btn.clicked.connect(self._open_stats)
        layout.addWidget(stats_btn)
        
        layout.addStretch()
        
        # Кнопка выхода
        logout_btn = QPushButton("Выход")
        logout_btn.clicked.connect(self._logout)
        layout.addWidget(logout_btn)
        
        panel.setLayout(layout)
        return panel
    
    def _create_class_grid(self):
        """Создать сетку класса"""
        panel = QFrame()
        layout = QVBoxLayout()
        
        # Заголовок
        title = QLabel("Схема класса")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Сетка мест
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(5)
        
        # Временно создаем сетку 5x6 (по умолчанию)
        self.seat_buttons = {}
        for row in range(5):
            for col in range(6):
                btn = QPushButton(f"Р{row+1}-М{col+1}")
                btn.setMinimumHeight(50)
                btn.setStyleSheet(f"background-color: rgb{COLORS['active']}")
                self.grid_layout.addWidget(btn, row, col)
                self.seat_buttons[(row, col)] = btn
        
        layout.addLayout(self.grid_layout)
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def _create_right_panel(self):
        """Создать правую панель со статистикой"""
        panel = QFrame()
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # Статистика урока
        stats_title = QLabel("Статистика урока")
        stats_font = QFont()
        stats_font.setBold(True)
        stats_title.setFont(stats_font)
        layout.addWidget(stats_title)
        
        self.time_label = QLabel("Время: 00:00:00")
        layout.addWidget(self.time_label)
        
        self.distractions_label = QLabel("Всего отвлечений: 0")
        layout.addWidget(self.distractions_label)
        
        self.rest_label = QLabel("Отдых: 0")
        layout.addWidget(self.rest_label)
        
        self.distraction_detail_label = QLabel("Отвлечение: 0")
        layout.addWidget(self.distraction_detail_label)
        
        layout.addSpacing(20)
        
        # Уведомления
        notif_title = QLabel("Последние уведомления")
        notif_font = QFont()
        notif_font.setBold(True)
        notif_title.setFont(notif_font)
        layout.addWidget(notif_title)
        
        self.notifications_list = QLabel("Нет уведомлений")
        self.notifications_list.setWordWrap(True)
        layout.addWidget(self.notifications_list)
        
        layout.addStretch()
        
        panel.setLayout(layout)
        return panel
    
    def load_user_config(self):
        """Загрузить конфигурацию пользователя"""
        config = self.db.get_class_config(self.user_id)
        if config:
            logger.info(f"Конфигурация класса загружена: {config.rows}x{config.columns}")
        else:
            logger.info("Конфигурация класса не найдена")
    
    def _start_lesson(self):
        """Начать урок"""
        self.current_lesson = self.db.create_lesson(self.user_id)
        if self.current_lesson:
            self.start_lesson_btn.setEnabled(False)
            self.end_lesson_btn.setEnabled(True)
            self.status_label.setText("Урок идет...")
            logger.info(f"Урок {self.current_lesson.id} начат")
            
            # Запустить таймер
            self.lesson_timer = QTimer()
            self.lesson_timer.timeout.connect(self._update_lesson_time)
            self.lesson_timer.start(1000)
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось начать урок")
    
    def _end_lesson(self):
        """Завершить урок"""
        if self.current_lesson:
            if self.lesson_timer:
                self.lesson_timer.stop()
            
            self.db.end_lesson(self.current_lesson.id)
            self.start_lesson_btn.setEnabled(True)
            self.end_lesson_btn.setEnabled(False)
            self.status_label.setText("Урок завершен")
            logger.info(f"Урок {self.current_lesson.id} завершен")
            
            QMessageBox.information(self, "Успех", "Урок завершен")
            self.current_lesson = None
    
    def _update_lesson_time(self):
        """Обновить время урока"""
        if self.current_lesson:
            from datetime import datetime
            elapsed = datetime.now() - self.current_lesson.start_time
            hours = elapsed.seconds // 3600
            minutes = (elapsed.seconds % 3600) // 60
            seconds = elapsed.seconds % 60
            self.time_label.setText(f"Время: {hours:02d}:{minutes:02d}:{seconds:02d}")
    
    def _open_settings(self):
        """Открыть настройки"""
        QMessageBox.information(self, "Настройки", "Функция настроек будет реализована позже")
    
    def _open_stats(self):
        """Открыть статистику"""
        QMessageBox.information(self, "Статистика", "Функция статистики будет реализована позже")
    
    def _logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(self, "Выход", "Вы уверены, что хотите выйти?")
        if reply == QMessageBox.Yes:
            self.logout_requested.emit()
