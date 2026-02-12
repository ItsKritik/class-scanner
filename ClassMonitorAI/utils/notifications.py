"""
Система уведомлений
"""

import logging
from datetime import datetime
from typing import List
from collections import deque

from config import NOTIFICATION_COOLDOWN, NOTIFICATION_HISTORY_SIZE

logger = logging.getLogger(__name__)


class Notification:
    """Класс уведомления"""
    
    def __init__(self, row: int, seat: int, notification_type: str):
        self.row = row
        self.seat = seat
        self.notification_type = notification_type
        self.timestamp = datetime.now()
    
    def __str__(self):
        type_name = "Отдыхает" if self.notification_type == "rest" else "Отвлекается"
        return f"{self.timestamp.strftime('%H:%M:%S')} - Ряд {self.row}, Место {self.seat} - {type_name}"


class NotificationManager:
    """Менеджер уведомлений"""
    
    def __init__(self):
        """Инициализировать менеджер уведомлений"""
        self.notifications: deque = deque(maxlen=NOTIFICATION_HISTORY_SIZE)
        self.last_notification_time = {}  # Для отслеживания cooldown
        logger.info("Менеджер уведомлений инициализирован")
    
    def add_notification(self, row: int, seat: int, notification_type: str) -> bool:
        """
        Добавить уведомление
        
        Args:
            row: Номер ряда
            seat: Номер места
            notification_type: Тип уведомления ('rest' или 'distraction')
            
        Returns:
            True если уведомление добавлено, False если отфильтровано
        """
        key = (row, seat, notification_type)
        now = datetime.now()
        
        # Проверить cooldown
        if key in self.last_notification_time:
            elapsed = (now - self.last_notification_time[key]).total_seconds()
            if elapsed < NOTIFICATION_COOLDOWN:
                return False
        
        notification = Notification(row, seat, notification_type)
        self.notifications.append(notification)
        self.last_notification_time[key] = now
        
        logger.info(f"Уведомление добавлено: {notification}")
        return True
    
    def get_recent_notifications(self, count: int = 10) -> List[Notification]:
        """Получить последние уведомления"""
        return list(self.notifications)[-count:]
    
    def get_all_notifications(self) -> List[Notification]:
        """Получить все уведомления"""
        return list(self.notifications)
    
    def clear(self):
        """Очистить историю уведомлений"""
        self.notifications.clear()
        self.last_notification_time.clear()
        logger.info("История уведомлений очищена")
