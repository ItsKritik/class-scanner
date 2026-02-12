"""
Модели данных для БД
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """Модель пользователя (учителя)"""
    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    created_at: Optional[datetime] = None

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "password_hash": self.password_hash,
            "created_at": self.created_at,
        }


@dataclass
class ClassConfig:
    """Модель конфигурации класса"""
    id: Optional[int] = None
    user_id: int = 0
    rows: int = 5
    columns: int = 6
    config_data: str = ""  # JSON

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "rows": self.rows,
            "columns": self.columns,
            "config_data": self.config_data,
        }


@dataclass
class Lesson:
    """Модель урока"""
    id: Optional[int] = None
    user_id: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_distractions: int = 0
    rest_count: int = 0
    distraction_count: int = 0

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_distractions": self.total_distractions,
            "rest_count": self.rest_count,
            "distraction_count": self.distraction_count,
        }


@dataclass
class Notification:
    """Модель уведомления"""
    id: Optional[int] = None
    lesson_id: int = 0
    timestamp: Optional[datetime] = None
    row_number: int = 0
    seat_number: int = 0
    notification_type: str = ""  # 'rest' или 'distraction'

    def to_dict(self):
        return {
            "id": self.id,
            "lesson_id": self.lesson_id,
            "timestamp": self.timestamp,
            "row_number": self.row_number,
            "seat_number": self.seat_number,
            "notification_type": self.notification_type,
        }
