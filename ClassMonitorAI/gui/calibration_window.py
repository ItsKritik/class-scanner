"""
Окно калибровки камеры
"""

import logging
import json
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QGridLayout, QFrame, QSpinBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap, QImage
import cv2
import numpy as np

from database import DatabaseManager
from utils import Camera

logger = logging.getLogger(__name__)


class CalibrationWindow(QMainWindow):
    """Окно калибровки камеры"""
    
    calibration_complete = pyqtSignal(dict)
    
    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = DatabaseManager()
        self.camera = Camera()
        self.config = self.db.get_class_config(user_id)
        
        # Переменные калибровки
        self.calibration_points = []
        self.calibration_data = {}
        self.camera_timer = None
        
        self.init_ui()
    
    def init_ui(self):
        """Инициализировать интерфейс"""
        self.setWindowTitle("Калибровка камеры")
        self.setGeometry(50, 50, 900, 700)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title = QLabel("Калибровка камеры")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)
        
        # Описание
        description = QLabel(
            "Калибровка помогает системе правильно определять расположение учащихся.\n"
            "Отметьте границы класса на видео с камеры."
        )
        main_layout.addWidget(description)
        
        main_layout.addSpacing(10)
        
        # Область видео
        video_frame = QFrame()
        video_frame.setStyleSheet("border: 2px solid #ccc;")
        video_layout = QVBoxLayout()
        
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("background-color: #000;")
        video_layout.addWidget(self.video_label)
        
        video_frame.setLayout(video_layout)
        main_layout.addWidget(video_frame)
        
        main_layout.addSpacing(10)
        
        # Информация о калибровке
        info_layout = QHBoxLayout()
        info_layout.setSpacing(20)
        
        self.status_label = QLabel("Статус: Подключение к камере...")
        info_layout.addWidget(self.status_label)
        
        info_layout.addStretch()
        
        self.points_label = QLabel("Отмечено точек: 0")
        info_layout.addWidget(self.points_label)
        
        main_layout.addLayout(info_layout)
        
        main_layout.addSpacing(10)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        start_btn = QPushButton("Начать калибровку")
        start_btn.clicked.connect(self._start_calibration)
        button_layout.addWidget(start_btn)
        
        reset_btn = QPushButton("Сброс")
        reset_btn.clicked.connect(self._reset_calibration)
        button_layout.addWidget(reset_btn)
        
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self._save_calibration)
        button_layout.addWidget(save_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        main_layout.addLayout(button_layout)
        
        central_widget.setLayout(main_layout)
    
    def _start_calibration(self):
        """Начать калибровку"""
        try:
            if not self.camera.connect():
                QMessageBox.critical(self, "Ошибка", "Не удалось подключиться к камере")
                return
            
            self.status_label.setText("Статус: Калибровка в процессе...")
            
            # Запустить таймер для захвата видео
            self.camera_timer = QTimer()
            self.camera_timer.timeout.connect(self._update_video)
            self.camera_timer.start(100)  # Обновлять каждые 100ms
            
            logger.info("Калибровка начата")
        except Exception as e:
            logger.error(f"Ошибка при начале калибровки: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка: {e}")
    
    def _update_video(self):
        """Обновить видео с камеры"""
        try:
            success, frame = self.camera.get_frame()
            
            if not success:
                return
            
            # Преобразовать кадр для отображения
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_frame.shape
            bytes_per_line = ch * w
            qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            
            # Отобразить кадр
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaledToWidth(640, Qt.SmoothTransformation)
            self.video_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            logger.error(f"Ошибка при обновлении видео: {e}")
    
    def _reset_calibration(self):
        """Сбросить калибровку"""
        self.calibration_points = []
        self.calibration_data = {}
        self.points_label.setText("Отмечено точек: 0")
        
        if self.camera_timer:
            self.camera_timer.stop()
        
        self.camera.disconnect()
        self.status_label.setText("Статус: Готово")
        self.video_label.clear()
        
        logger.info("Калибровка сброшена")
    
    def _save_calibration(self):
        """Сохранить калибровку"""
        try:
            if not self.calibration_data:
                QMessageBox.warning(self, "Ошибка", "Калибровка не выполнена")
                return
            
            # Сохранить конфигурацию с данными калибровки
            config_json = json.dumps(self.calibration_data)
            
            if self.config:
                self.db.save_class_config(
                    self.user_id,
                    self.config.rows,
                    self.config.columns,
                    config_json
                )
            else:
                self.db.save_class_config(
                    self.user_id,
                    5,
                    6,
                    config_json
                )
            
            QMessageBox.information(self, "Успех", "Калибровка сохранена")
            logger.info("Калибровка сохранена")
            
            self.calibration_complete.emit(self.calibration_data)
            
        except Exception as e:
            logger.error(f"Ошибка при сохранении калибровки: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {e}")
    
    def closeEvent(self, event):
        """Обработать закрытие окна"""
        if self.camera_timer:
            self.camera_timer.stop()
        
        self.camera.disconnect()
        event.accept()
