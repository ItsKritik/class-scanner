"""
Детекция людей с использованием YOLOv8
"""

import logging
import numpy as np
from typing import List, Tuple
from ultralytics import YOLO

from config import YOLO_MODEL, YOLO_CONFIDENCE, YOLO_IOU

logger = logging.getLogger(__name__)


class Detection:
    """Класс для хранения информации об обнаруженном человеке"""
    
    def __init__(self, x1: float, y1: float, x2: float, y2: float, confidence: float):
        """
        Инициализировать детекцию
        
        Args:
            x1, y1: Левый верхний угол bounding box
            x2, y2: Правый нижний угол bounding box
            confidence: Уверенность детекции (0-1)
        """
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.confidence = confidence
        self.center_x = (x1 + x2) / 2
        self.center_y = (y1 + y2) / 2
        self.width = x2 - x1
        self.height = y2 - y1
    
    def to_dict(self):
        """Преобразовать в словарь"""
        return {
            "x1": self.x1,
            "y1": self.y1,
            "x2": self.x2,
            "y2": self.y2,
            "confidence": self.confidence,
            "center_x": self.center_x,
            "center_y": self.center_y,
            "width": self.width,
            "height": self.height,
        }


class Detector:
    """Детектор людей на основе YOLOv8"""
    
    def __init__(self, model_name: str = YOLO_MODEL):
        """
        Инициализировать детектор
        
        Args:
            model_name: Имя модели YOLOv8 (nano, small, medium, large, xlarge)
        """
        logger.info(f"Инициализация детектора YOLOv8 ({model_name})")
        try:
            self.model = YOLO(model_name)
            self.confidence_threshold = YOLO_CONFIDENCE
            self.iou_threshold = YOLO_IOU
            logger.info("Детектор YOLOv8 инициализирован успешно")
        except Exception as e:
            logger.error(f"Ошибка при инициализации детектора: {e}")
            self.model = None
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Обнаружить людей на кадре
        
        Args:
            frame: Кадр видео (numpy array, BGR)
            
        Returns:
            Список обнаруженных людей (Detection объекты)
        """
        if self.model is None:
            logger.warning("Модель не инициализирована")
            return []
        
        try:
            # Запустить детекцию
            results = self.model(
                frame,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                verbose=False
            )
            
            detections = []
            
            # Обработать результаты
            if results and len(results) > 0:
                result = results[0]
                
                # Получить bounding boxes
                if result.boxes is not None:
                    boxes = result.boxes
                    
                    for box in boxes:
                        # Получить координаты
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Фильтровать только людей (класс 0 в COCO)
                        if class_id == 0:
                            detection = Detection(x1, y1, x2, y2, confidence)
                            detections.append(detection)
            
            logger.debug(f"Обнаружено {len(detections)} людей")
            return detections
            
        except Exception as e:
            logger.error(f"Ошибка при детекции: {e}")
            return []
    
    def detect_batch(self, frames: List[np.ndarray]) -> List[List[Detection]]:
        """
        Обнаружить людей на нескольких кадрах
        
        Args:
            frames: Список кадров видео
            
        Returns:
            Список списков детекций для каждого кадра
        """
        results = []
        for frame in frames:
            results.append(self.detect(frame))
        return results
