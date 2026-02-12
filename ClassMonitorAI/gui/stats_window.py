"""
Окно статистики по итогам урока
"""

import logging
from datetime import datetime
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QTextEdit, QFileDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database import DatabaseManager

logger = logging.getLogger(__name__)


class StatsWindow(QMainWindow):
    """Окно статистики по итогам урока"""
    
    def __init__(self, lesson_id: int, parent=None):
        super().__init__(parent)
        self.lesson_id = lesson_id
        self.db = DatabaseManager()
        self.lesson = self.db.get_lesson(lesson_id)
        
        self.init_ui()
        self.load_stats()
    
    def init_ui(self):
        """Инициализировать интерфейс"""
        self.setWindowTitle("Статистика урока")
        self.setGeometry(100, 100, 600, 700)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Заголовок
        title = QLabel("Статистика урока")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        main_layout.addWidget(title)
        
        # Информация об уроке
        info_layout = QVBoxLayout()
        info_layout.setSpacing(10)
        
        # Дата
        date_label = QLabel("Дата:")
        date_font = QFont()
        date_font.setBold(True)
        date_label.setFont(date_font)
        info_layout.addWidget(date_label)
        
        if self.lesson and self.lesson.start_time:
            date_str = self.lesson.start_time.strftime("%d.%m.%Y")
            self.date_value = QLabel(date_str)
        else:
            self.date_value = QLabel("Неизвестно")
        info_layout.addWidget(self.date_value)
        
        # Время начала
        start_time_label = QLabel("Время начала:")
        start_time_label.setFont(date_font)
        info_layout.addWidget(start_time_label)
        
        if self.lesson and self.lesson.start_time:
            start_str = self.lesson.start_time.strftime("%H:%M:%S")
            self.start_time_value = QLabel(start_str)
        else:
            self.start_time_value = QLabel("Неизвестно")
        info_layout.addWidget(self.start_time_value)
        
        # Время окончания
        end_time_label = QLabel("Время окончания:")
        end_time_label.setFont(date_font)
        info_layout.addWidget(end_time_label)
        
        if self.lesson and self.lesson.end_time:
            end_str = self.lesson.end_time.strftime("%H:%M:%S")
            self.end_time_value = QLabel(end_str)
        else:
            self.end_time_value = QLabel("Урок не завершен")
        info_layout.addWidget(self.end_time_value)
        
        # Длительность
        duration_label = QLabel("Длительность:")
        duration_label.setFont(date_font)
        info_layout.addWidget(duration_label)
        
        if self.lesson and self.lesson.start_time and self.lesson.end_time:
            duration = self.lesson.end_time - self.lesson.start_time
            minutes = duration.total_seconds() / 60
            self.duration_value = QLabel(f"{int(minutes)} минут")
        else:
            self.duration_value = QLabel("Неизвестно")
        info_layout.addWidget(self.duration_value)
        
        main_layout.addLayout(info_layout)
        main_layout.addSpacing(20)
        
        # Статистика отвлечений
        stats_label = QLabel("Статистика отвлечений:")
        stats_label.setFont(date_font)
        main_layout.addWidget(stats_label)
        
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(10)
        
        # Всего отвлечений
        total_label = QLabel("Всего отвлечений:")
        total_label.setFont(date_font)
        stats_layout.addWidget(total_label)
        
        if self.lesson:
            self.total_value = QLabel(str(self.lesson.total_distractions))
        else:
            self.total_value = QLabel("0")
        self.total_value.setFont(QFont("Arial", 14, QFont.Bold))
        stats_layout.addWidget(self.total_value)
        
        # Отдых
        rest_label = QLabel("Отдых (голова на парте):")
        rest_label.setFont(date_font)
        stats_layout.addWidget(rest_label)
        
        if self.lesson:
            self.rest_value = QLabel(str(self.lesson.rest_count))
        else:
            self.rest_value = QLabel("0")
        self.rest_value.setFont(QFont("Arial", 14, QFont.Bold))
        stats_layout.addWidget(self.rest_value)
        
        # Отвлечение
        distraction_label = QLabel("Отвлечение (разговоры, телефон):")
        distraction_label.setFont(date_font)
        stats_layout.addWidget(distraction_label)
        
        if self.lesson:
            self.distraction_value = QLabel(str(self.lesson.distraction_count))
        else:
            self.distraction_value = QLabel("0")
        self.distraction_value.setFont(QFont("Arial", 14, QFont.Bold))
        stats_layout.addWidget(self.distraction_value)
        
        main_layout.addLayout(stats_layout)
        main_layout.addSpacing(20)
        
        # Уведомления
        notif_label = QLabel("Последние уведомления:")
        notif_label.setFont(date_font)
        main_layout.addWidget(notif_label)
        
        self.notifications_text = QTextEdit()
        self.notifications_text.setReadOnly(True)
        self.notifications_text.setMinimumHeight(150)
        main_layout.addWidget(self.notifications_text)
        
        main_layout.addSpacing(20)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        export_btn = QPushButton("Экспорт в TXT")
        export_btn.clicked.connect(self._export_to_txt)
        button_layout.addWidget(export_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        
        main_layout.addLayout(button_layout)
        
        central_widget.setLayout(main_layout)
    
    def load_stats(self):
        """Загрузить статистику"""
        try:
            if not self.lesson:
                logger.warning(f"Урок {self.lesson_id} не найден")
                return
            
            # Загрузить уведомления
            notifications = self.db.get_lesson_notifications(self.lesson_id)
            
            if notifications:
                notif_text = ""
                for notif in notifications[-20:]:  # Последние 20
                    time_str = notif.timestamp.strftime("%H:%M:%S") if notif.timestamp else "?"
                    behavior = "Отдыхает" if notif.notification_type == "rest" else "Отвлекается"
                    notif_text += f"{time_str} - Ряд {notif.row_number}, Место {notif.seat_number} - {behavior}\n"
                
                self.notifications_text.setText(notif_text)
            else:
                self.notifications_text.setText("Нет уведомлений")
            
            logger.info(f"Статистика урока {self.lesson_id} загружена")
        except Exception as e:
            logger.error(f"Ошибка при загрузке статистики: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка при загрузке статистики: {e}")
    
    def _export_to_txt(self):
        """Экспортировать статистику в TXT"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить статистику",
                f"статистика_урока_{self.lesson_id}.txt",
                "Text Files (*.txt)"
            )
            
            if not file_path:
                return
            
            # Подготовить текст
            text = self._generate_report()
            
            # Сохранить в файл
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            QMessageBox.information(self, "Успех", f"Статистика сохранена в {file_path}")
            logger.info(f"Статистика экспортирована в {file_path}")
        except Exception as e:
            logger.error(f"Ошибка при экспорте: {e}")
            QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {e}")
    
    def _generate_report(self) -> str:
        """Сгенерировать отчет"""
        report = "=" * 60 + "\n"
        report += "СТАТИСТИКА УРОКА\n"
        report += "=" * 60 + "\n\n"
        
        if self.lesson:
            report += f"Дата: {self.date_value.text()}\n"
            report += f"Время начала: {self.start_time_value.text()}\n"
            report += f"Время окончания: {self.end_time_value.text()}\n"
            report += f"Длительность: {self.duration_value.text()}\n\n"
            
            report += "=" * 60 + "\n"
            report += "СТАТИСТИКА ОТВЛЕЧЕНИЙ\n"
            report += "=" * 60 + "\n\n"
            
            report += f"Всего отвлечений: {self.total_value.text()}\n"
            report += f"Отдых (голова на парте): {self.rest_value.text()}\n"
            report += f"Отвлечение (разговоры, телефон): {self.distraction_value.text()}\n\n"
            
            report += "=" * 60 + "\n"
            report += "ПОСЛЕДНИЕ УВЕДОМЛЕНИЯ\n"
            report += "=" * 60 + "\n\n"
            
            report += self.notifications_text.toPlainText()
        
        return report
