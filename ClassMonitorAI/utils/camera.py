"""
Работа с камерой
"""

import logging
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class Camera:
    """Менеджер камеры"""
    
    def __init__(self, camera_id: int = 0):
        """
        Инициализировать камеру
        
        Args:
            camera_id: ID камеры (0 для встроенной)
        """
        self.camera_id = camera_id
        self.cap = None
        self.is_connected = False
        
    def connect(self) -> bool:
        """Подключиться к камере"""
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            if self.cap.isOpened():
                self.is_connected = True
                logger.info(f"Камера {self.camera_id} подключена")
                return True
            else:
                logger.error(f"Не удалось открыть камеру {self.camera_id}")
                return False
        except Exception as e:
            logger.error(f"Ошибка при подключении к камере: {e}")
            return False
    
    def disconnect(self):
        """Отключиться от камеры"""
        if self.cap:
            self.cap.release()
            self.is_connected = False
            logger.info("Камера отключена")
    
    def get_frame(self) -> tuple:
        """
        Получить кадр с камеры
        
        Returns:
            (успех, кадр)
        """
        if not self.is_connected or not self.cap:
            return False, None
        
        try:
            ret, frame = self.cap.read()
            if ret:
                return True, frame
            else:
                logger.warning("Не удалось получить кадр с камеры")
                return False, None
        except Exception as e:
            logger.error(f"Ошибка при получении кадра: {e}")
            return False, None
    
    def set_resolution(self, width: int, height: int):
        """Установить разрешение камеры"""
        if self.cap:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    
    def set_fps(self, fps: int):
        """Установить FPS камеры"""
        if self.cap:
            self.cap.set(cv2.CAP_PROP_FPS, fps)
