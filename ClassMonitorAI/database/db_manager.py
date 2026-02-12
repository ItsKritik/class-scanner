"""
Менеджер базы данных SQLite
"""

import sqlite3
import logging
from datetime import datetime
from typing import Optional, List
from pathlib import Path

import bcrypt

from config import DB_PATH, DB_TIMEOUT, PASSWORD_HASH_ROUNDS
from .models import User, ClassConfig, Lesson, Notification

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Менеджер для работы с SQLite БД"""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self):
        """Получить подключение к БД"""
        conn = sqlite3.connect(str(self.db_path), timeout=DB_TIMEOUT)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Инициализировать БД и создать таблицы"""
        conn = self._get_connection()
        cursor = conn.cursor()

        try:
            # Таблица пользователей
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Таблица конфигурации класса
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS class_config (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    rows INTEGER NOT NULL,
                    columns INTEGER NOT NULL,
                    config_data TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)

            # Таблица уроков
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    start_time TIMESTAMP NOT NULL,
                    end_time TIMESTAMP,
                    total_distractions INTEGER DEFAULT 0,
                    rest_count INTEGER DEFAULT 0,
                    distraction_count INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            """)

            # Таблица уведомлений
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_id INTEGER NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    row_number INTEGER NOT NULL,
                    seat_number INTEGER NOT NULL,
                    notification_type TEXT NOT NULL,
                    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
                )
            """)

            conn.commit()
            logger.info(f"БД инициализирована: {self.db_path}")
        except Exception as e:
            logger.error(f"Ошибка при инициализации БД: {e}")
            raise
        finally:
            conn.close()

    # ===== Операции с пользователями =====

    def create_user(self, username: str, password: str) -> Optional[User]:
        """Создать нового пользователя"""
        try:
            password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(PASSWORD_HASH_ROUNDS))
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO users (username, password_hash)
                VALUES (?, ?)
            """, (username, password_hash.decode()))
            
            conn.commit()
            user_id = cursor.lastrowid
            
            logger.info(f"Создан пользователь: {username}")
            return self.get_user_by_id(user_id)
        except sqlite3.IntegrityError:
            logger.warning(f"Пользователь {username} уже существует")
            return None
        except Exception as e:
            logger.error(f"Ошибка при создании пользователя: {e}")
            return None
        finally:
            conn.close()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Получить пользователя по имени"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            
            if row:
                return User(
                    id=row["id"],
                    username=row["username"],
                    password_hash=row["password_hash"],
                    created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
                )
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении пользователя: {e}")
            return None
        finally:
            conn.close()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Получить пользователя по ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            
            if row:
                return User(
                    id=row["id"],
                    username=row["username"],
                    password_hash=row["password_hash"],
                    created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
                )
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении пользователя по ID: {e}")
            return None
        finally:
            conn.close()

    def verify_password(self, username: str, password: str) -> bool:
        """Проверить пароль пользователя"""
        try:
            user = self.get_user_by_username(username)
            if not user:
                return False
            
            return bcrypt.checkpw(password.encode(), user.password_hash.encode())
        except Exception as e:
            logger.error(f"Ошибка при проверке пароля: {e}")
            return False

    def change_password(self, user_id: int, new_password: str) -> bool:
        """Изменить пароль пользователя"""
        try:
            password_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt(PASSWORD_HASH_ROUNDS))
            
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users SET password_hash = ? WHERE id = ?
            """, (password_hash.decode(), user_id))
            
            conn.commit()
            logger.info(f"Пароль пользователя {user_id} изменен")
            return True
        except Exception as e:
            logger.error(f"Ошибка при изменении пароля: {e}")
            return False
        finally:
            conn.close()

    # ===== Операции с конфигурацией класса =====

    def save_class_config(self, user_id: int, rows: int, columns: int, config_data: str = "") -> Optional[ClassConfig]:
        """Сохранить конфигурацию класса"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Проверить, существует ли конфиг для этого пользователя
            cursor.execute("SELECT id FROM class_config WHERE user_id = ?", (user_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Обновить существующий
                cursor.execute("""
                    UPDATE class_config 
                    SET rows = ?, columns = ?, config_data = ?
                    WHERE user_id = ?
                """, (rows, columns, config_data, user_id))
                config_id = existing["id"]
            else:
                # Создать новый
                cursor.execute("""
                    INSERT INTO class_config (user_id, rows, columns, config_data)
                    VALUES (?, ?, ?, ?)
                """, (user_id, rows, columns, config_data))
                config_id = cursor.lastrowid
            
            conn.commit()
            logger.info(f"Конфигурация класса сохранена для пользователя {user_id}")
            return self.get_class_config(user_id)
        except Exception as e:
            logger.error(f"Ошибка при сохранении конфигурации класса: {e}")
            return None
        finally:
            conn.close()

    def get_class_config(self, user_id: int) -> Optional[ClassConfig]:
        """Получить конфигурацию класса пользователя"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM class_config WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            
            if row:
                return ClassConfig(
                    id=row["id"],
                    user_id=row["user_id"],
                    rows=row["rows"],
                    columns=row["columns"],
                    config_data=row["config_data"] or ""
                )
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении конфигурации класса: {e}")
            return None
        finally:
            conn.close()

    # ===== Операции с уроками =====

    def create_lesson(self, user_id: int) -> Optional[Lesson]:
        """Создать новый урок"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO lessons (user_id, start_time)
                VALUES (?, ?)
            """, (user_id, datetime.now()))
            
            conn.commit()
            lesson_id = cursor.lastrowid
            
            logger.info(f"Создан урок {lesson_id} для пользователя {user_id}")
            return self.get_lesson(lesson_id)
        except Exception as e:
            logger.error(f"Ошибка при создании урока: {e}")
            return None
        finally:
            conn.close()

    def get_lesson(self, lesson_id: int) -> Optional[Lesson]:
        """Получить урок по ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,))
            row = cursor.fetchone()
            
            if row:
                return Lesson(
                    id=row["id"],
                    user_id=row["user_id"],
                    start_time=datetime.fromisoformat(row["start_time"]) if row["start_time"] else None,
                    end_time=datetime.fromisoformat(row["end_time"]) if row["end_time"] else None,
                    total_distractions=row["total_distractions"],
                    rest_count=row["rest_count"],
                    distraction_count=row["distraction_count"]
                )
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении урока: {e}")
            return None
        finally:
            conn.close()

    def end_lesson(self, lesson_id: int) -> bool:
        """Завершить урок"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE lessons SET end_time = ? WHERE id = ?
            """, (datetime.now(), lesson_id))
            
            conn.commit()
            logger.info(f"Урок {lesson_id} завершен")
            return True
        except Exception as e:
            logger.error(f"Ошибка при завершении урока: {e}")
            return False
        finally:
            conn.close()

    def update_lesson_stats(self, lesson_id: int, rest_count: int = 0, distraction_count: int = 0) -> bool:
        """Обновить статистику урока"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            total = rest_count + distraction_count
            cursor.execute("""
                UPDATE lessons 
                SET total_distractions = ?, rest_count = ?, distraction_count = ?
                WHERE id = ?
            """, (total, rest_count, distraction_count, lesson_id))
            
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Ошибка при обновлении статистики урока: {e}")
            return False
        finally:
            conn.close()

    def get_user_lessons(self, user_id: int, limit: int = 10) -> List[Lesson]:
        """Получить последние уроки пользователя"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM lessons 
                WHERE user_id = ? 
                ORDER BY start_time DESC 
                LIMIT ?
            """, (user_id, limit))
            
            lessons = []
            for row in cursor.fetchall():
                lessons.append(Lesson(
                    id=row["id"],
                    user_id=row["user_id"],
                    start_time=datetime.fromisoformat(row["start_time"]) if row["start_time"] else None,
                    end_time=datetime.fromisoformat(row["end_time"]) if row["end_time"] else None,
                    total_distractions=row["total_distractions"],
                    rest_count=row["rest_count"],
                    distraction_count=row["distraction_count"]
                ))
            
            return lessons
        except Exception as e:
            logger.error(f"Ошибка при получении уроков пользователя: {e}")
            return []
        finally:
            conn.close()

    # ===== Операции с уведомлениями =====

    def add_notification(self, lesson_id: int, row_number: int, seat_number: int, notification_type: str) -> Optional[Notification]:
        """Добавить уведомление"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO notifications (lesson_id, row_number, seat_number, notification_type, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (lesson_id, row_number, seat_number, notification_type, datetime.now()))
            
            conn.commit()
            notification_id = cursor.lastrowid
            
            return self.get_notification(notification_id)
        except Exception as e:
            logger.error(f"Ошибка при добавлении уведомления: {e}")
            return None
        finally:
            conn.close()

    def get_notification(self, notification_id: int) -> Optional[Notification]:
        """Получить уведомление по ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM notifications WHERE id = ?", (notification_id,))
            row = cursor.fetchone()
            
            if row:
                return Notification(
                    id=row["id"],
                    lesson_id=row["lesson_id"],
                    timestamp=datetime.fromisoformat(row["timestamp"]) if row["timestamp"] else None,
                    row_number=row["row_number"],
                    seat_number=row["seat_number"],
                    notification_type=row["notification_type"]
                )
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении уведомления: {e}")
            return None
        finally:
            conn.close()

    def get_lesson_notifications(self, lesson_id: int) -> List[Notification]:
        """Получить все уведомления урока"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM notifications 
                WHERE lesson_id = ? 
                ORDER BY timestamp DESC
            """, (lesson_id,))
            
            notifications = []
            for row in cursor.fetchall():
                notifications.append(Notification(
                    id=row["id"],
                    lesson_id=row["lesson_id"],
                    timestamp=datetime.fromisoformat(row["timestamp"]) if row["timestamp"] else None,
                    row_number=row["row_number"],
                    seat_number=row["seat_number"],
                    notification_type=row["notification_type"]
                ))
            
            return notifications
        except Exception as e:
            logger.error(f"Ошибка при получении уведомлений урока: {e}")
            return []
        finally:
            conn.close()
