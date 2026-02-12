"""
Окно настройки класса
"""

import logging
import json
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QPushButton, QMessageBox, QGridLayout, QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database import DatabaseManager

logger = logging.getLogger(__name__)


class SettingsWindow(QMainWindow):
    """Окно настройки класса"""
    
    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.db = DatabaseManager()
        self.config = self.db.get_class_config(user_id)
        
        self.init_ui()
        self.load_config()
    
    def init_ui(self):
        """Инициализировать интерфейс"""
        self.setWindowTitle("Настройки класса")
        self.setGeometry(100, 100, 600, 500)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title = QLabel("Настройки класса")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)
        
        # Описание
        description = QLabel(
            "Настройте расположение мест в вашем классе.\n"
            "Укажите количество рядов и мест в каждом ряду."
        )
        main_layout.addWidget(description)
        
        main_layout.addSpacing(20)
        
        # Параметры сетки
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)
        
        # Количество рядов
        rows_label = QLabel("Количество рядов:")
        rows_font = QFont()
        rows_font.setBold(True)
        rows_label.setFont(rows_font)
        grid_layout.addWidget(rows_label, 0, 0)
        
        self.rows_spinbox = QSpinBox()
        self.rows_spinbox.setMinimum(1)
        self.rows_spinbox.setMaximum(10)
        self.rows_spinbox.setValue(5)
        self.rows_spinbox.valueChanged.connect(self._on_grid_changed)
        grid_layout.addWidget(self.rows_spinbox, 0, 1)
        
        # Количество мест в ряду
        cols_label = QLabel("Количество мест в ряду:")
        cols_label.setFont(rows_font)
        grid_layout.addWidget(cols_label, 1, 0)
        
        self.cols_spinbox = QSpinBox()
        self.cols_spinbox.setMinimum(1)
        self.cols_spinbox.setMaximum(10)
        self.cols_spinbox.setValue(6)
        self.cols_spinbox.valueChanged.connect(self._on_grid_changed)
        grid_layout.addWidget(self.cols_spinbox, 1, 1)
        
        main_layout.addLayout(grid_layout)
        
        main_layout.addSpacing(20)
        
        # Предпросмотр сетки
        preview_label = QLabel("Предпросмотр сетки:")
        preview_label.setFont(rows_font)
        main_layout.addWidget(preview_label)
        
        # Область предпросмотра
        preview_frame = QFrame()
        preview_frame.setStyleSheet("border: 1px solid #ccc; padding: 10px;")
        preview_layout = QVBoxLayout()
        
        self.preview_grid = QGridLayout()
        self.preview_grid.setSpacing(5)
        self.preview_widgets = []
        
        preview_layout.addLayout(self.preview_grid)
        preview_frame.setLayout(preview_layout)
        main_layout.addWidget(preview_frame)
        
        main_layout.addSpacing(20)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        calibration_btn = QPushButton("Калибровка камеры")
        calibration_btn.clicked.connect(self._open_calibration)
        button_layout.addWidget(calibration_btn)
        
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self._save_config)
        button_layout.addWidget(save_btn)
        
        reset_btn = QPushButton("Сброс")
        reset_btn.clicked.connect(self._reset_config)
        button_layout.addWidget(reset_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        main_layout.addLayout(button_layout)
        
        central_widget.setLayout(main_layout)
    
    def load_config(self):
        """Загрузить конфигурацию"""
        try:
            if self.config:
                self.rows_spinbox.setValue(self.config.rows)
                self.cols_spinbox.setValue(self.config.columns)
            
            self._update_preview()
            logger.info(f"Конфигурация класса загружена: {self.rows_spinbox.value()}x{self.cols_spinbox.value()}")
        except Exception as e:
            logger.error(f"Ошибка при загрузке конфигурации: {e}")
    
    def _on_grid_changed(self):
        """Обработать изменение сетки"""
        self._update_preview()
    
    def _update_preview(self):
        """Обновить предпросмотр сетки"""
        # Очистить старый предпросмотр
        while self.preview_grid.count():
            item = self.preview_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.preview_widgets = []
        
        # Создать новый предпросмотр
        rows = self.rows_spinbox.value()
        cols = self.cols_spinbox.value()
        
        for row in range(rows):
            for col in range(cols):
                btn = QPushButton(f"Р{row+1}-М{col+1}")
                btn.setMaximumWidth(50)
                btn.setMaximumHeight(40)
                btn.setStyleSheet("background-color: #90EE90; font-size: 8px;")
                self.preview_grid.addWidget(btn, row, col)
                self.preview_widgets.append(btn)
    
    def _save_config(self):
        """Сохранить конфигурацию"""
        try:
            rows = self.rows_spinbox.value()
            cols = self.cols_spinbox.value()
            
            config = self.db.save_class_config(self.user_id, rows, cols, "")
            
            if config:
                QMessageBox.information(
                    self,
                    "Успех",
                    f"Конфигурация класса сохранена: {rows}x{cols}"
                )
                logger.info(f"Конфигурация класса сохранена: {rows}x{cols}")
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось сохранить конфигурацию")
        except Exception as e:
            logger.error(f"Ошибка при сохранении конфигурации: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка при сохранении: {e}")
    
    def _reset_config(self):
        """Сбросить конфигурацию на значения по умолчанию"""
        self.rows_spinbox.setValue(5)
        self.cols_spinbox.setValue(6)
        self._update_preview()
    
    def _open_calibration(self):
        """Открыть окно калибровки"""
        from .calibration_window import CalibrationWindow
        
        calibration_window = CalibrationWindow(self.user_id, self)
        calibration_window.exec_()
