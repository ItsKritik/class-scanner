"""
Окно мониторинга с интеграцией компьютерного зрения
"""

import logging
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QGridLayout, QFrame, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPixmap
import numpy as np
import cv2

from config import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from database import DatabaseManager
from vision import VideoProcessor, BehaviorState
from utils import Camera, NotificationManager, AudioManager

logger = logging.getLogger(__name__)


class VideoProcessingThread(QThread):
    """Поток для обработки видео"""
    
    frame_processed = pyqtSignal(dict)  # Сигнал с результатами обработки
    error_occurred = pyqtSignal(str)   # Сигнал об ошибке
    
    def __init__(self, camera: Camera, processor: VideoProcessor):
        super().__init__()
        self.camera = camera
        self.processor = processor
        self.is_running = False
    
    def run(self):
        """Запустить обработку видео"""
        self.is_running = True
        
        while self.is_running:
            try:
                success, frame = self.camera.get_frame()
                
                if not success:
                    self.error_occurred.emit("Не удалось получить кадр с камеры")
                    continue
                
                # Обработать кадр
                result = self.processor.process_frame(frame)
                
                # Отправить результаты
                self.frame_processed.emit({
                    "tracked_persons": result.tracked_persons,
                    "behaviors": result.behaviors,
                    "frame_number": result.frame_number,
                    "processing_time": result.processing_time,
                })
                
            except Exception as e:
                logger.error(f"Ошибка при обработке видео: {e}")
                self.error_occurred.emit(f"Ошибка: {str(e)}")
    
    def stop(self):
        """Остановить обработку видео"""
        self.is_running = False
        self.wait()


class MonitoringWindow(QMainWindow):
    """Окно мониторинга с компьютерным зрением"""
    
    logout_requested = pyqtSignal()
    
    def __init__(self, user_id: int):
        super().__init__()
        self.user_id = user_id
        self.db = DatabaseManager()
        self.current_lesson = None
        self.lesson_timer = None
        
        # Компоненты компьютерного зрения
        self.camera = Camera()
        self.processor = VideoProcessor()
        self.notification_manager = NotificationManager()
        self.audio_manager = AudioManager()
        
        # Поток обработки видео
        self.video_thread = None
        
        # Состояние мест в классе
        self.seat_states = {}  # {(row, col): state}
        self.seat_buttons = {}  # {(row, col): button}
        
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
        self.fps_label = QLabel("FPS: 0")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        status_layout.addWidget(self.fps_label)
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
                self.seat_states[(row, col)] = "active"
        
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
        
        # Область прокрутки для уведомлений
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        self.notifications_widget = QWidget()
        self.notifications_layout = QVBoxLayout()
        self.notifications_widget.setLayout(self.notifications_layout)
        scroll_area.setWidget(self.notifications_widget)
        
        layout.addWidget(scroll_area)
        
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
            # Подключиться к камере
            if not self.camera.connect():
                QMessageBox.critical(self, "Ошибка", "Не удалось подключиться к камере")
                return
            
            # Запустить поток обработки видео
            self.video_thread = VideoProcessingThread(self.camera, self.processor)
            self.video_thread.frame_processed.connect(self._on_frame_processed)
            self.video_thread.error_occurred.connect(self._on_video_error)
            self.video_thread.start()
            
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
            # Остановить поток обработки видео
            if self.video_thread:
                self.video_thread.stop()
                self.video_thread = None
            
            # Отключиться от камеры
            self.camera.disconnect()
            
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
    
    def _on_frame_processed(self, data: dict):
        """Обработать результаты обработки кадра"""
        try:
            behaviors = data.get("behaviors", {})
            
            # Обновить состояние мест
            for person_id, behavior in behaviors.items():
                # Преобразовать person_id в координаты (упрощенно)
                row = person_id // 6
                col = person_id % 6
                
                if (row, col) in self.seat_buttons:
                    # Обновить цвет кнопки
                    if behavior == BehaviorState.ACTIVE:
                        color = COLORS['active']
                    elif behavior == BehaviorState.REST:
                        color = COLORS['rest']
                    elif behavior == BehaviorState.DISTRACTION:
                        color = COLORS['distraction']
                    else:
                        color = COLORS['active']
                    
                    self.seat_buttons[(row, col)].setStyleSheet(f"background-color: rgb{color}")
                    self.seat_states[(row, col)] = behavior
                    
                    # Добавить уведомление если нужно
                    if behavior != "active":
                        if self.notification_manager.add_notification(row + 1, col + 1, behavior):
                            self._add_notification_to_ui(row + 1, col + 1, behavior)
                            self.audio_manager.play_alert()
            
            # Обновить FPS
            processing_time = data.get("processing_time", 0)
            if processing_time > 0:
                fps = 1.0 / processing_time
                self.fps_label.setText(f"FPS: {fps:.1f}")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке результатов: {e}")
    
    def _on_video_error(self, error_msg: str):
        """Обработать ошибку видео"""
        logger.error(f"Ошибка видео: {error_msg}")
        QMessageBox.warning(self, "Ошибка видео", error_msg)
    
    def _add_notification_to_ui(self, row: int, col: int, behavior: str):
        """Добавить уведомление в UI"""
        try:
            behavior_name = "Отдыхает" if behavior == "rest" else "Отвлекается"
            notif_text = f"Ряд {row}, Место {col} - {behavior_name}"
            
            label = QLabel(notif_text)
            self.notifications_layout.insertWidget(0, label)
            
            # Ограничить количество уведомлений
            while self.notifications_layout.count() > 10:
                item = self.notifications_layout.takeAt(self.notifications_layout.count() - 1)
                if item.widget():
                    item.widget().deleteLater()
        except Exception as e:
            logger.error(f"Ошибка при добавлении уведомления в UI: {e}")
    
    def _open_settings(self):
        """Открыть настройки"""
        from .settings_window import SettingsWindow
        
        settings_window = SettingsWindow(self.user_id, self)
        settings_window.exec_()
        
        # Перезагрузить конфигурацию
        self.load_user_config()
    
    def _open_stats(self):
        """Открыть статистику"""
        if not self.current_lesson:
            QMessageBox.warning(self, "Ошибка", "Урок не начат")
            return
        
        from .stats_window import StatsWindow
        
        stats_window = StatsWindow(self.current_lesson.id, self)
        stats_window.exec_()
    
    def _logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(self, "Выход", "Вы уверены, что хотите выйти?")
        if reply == QMessageBox.Yes:
            # Остановить урок если он идет
            if self.current_lesson:
                self._end_lesson()
            
            self.logout_requested.emit()
    
    def closeEvent(self, event):
        """Обработать закрытие окна"""
        if self.current_lesson:
            self._end_lesson()
        
        self.processor.close()
        event.accept()
