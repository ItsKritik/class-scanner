"""
Трекинг людей между кадрами
"""

import logging
from typing import Dict, List, Tuple
import numpy as np

from .detector import Detection

logger = logging.getLogger(__name__)


class TrackedPerson:
    """Класс для отслеживания одного человека"""
    
    def __init__(self, person_id: int, detection: Detection):
        """
        Инициализировать отслеживание человека
        
        Args:
            person_id: ID человека
            detection: Начальная детекция
        """
        self.person_id = person_id
        self.detection = detection
        self.frames_without_detection = 0
        self.history: List[Detection] = [detection]
    
    def update(self, detection: Detection):
        """Обновить детекцию"""
        self.detection = detection
        self.frames_without_detection = 0
        self.history.append(detection)
    
    def increment_missing_frames(self):
        """Увеличить счетчик кадров без детекции"""
        self.frames_without_detection += 1
    
    def get_center(self) -> Tuple[float, float]:
        """Получить центр bounding box"""
        return (self.detection.center_x, self.detection.center_y)


class Tracker:
    """Трекер людей на основе IoU (Intersection over Union)"""
    
    def __init__(self, max_missing_frames: int = 30, iou_threshold: float = 0.3):
        """
        Инициализировать трекер
        
        Args:
            max_missing_frames: Максимальное количество кадров без детекции
            iou_threshold: Порог IoU для связывания детекций
        """
        logger.info("Инициализация трекера")
        self.tracked_persons: Dict[int, TrackedPerson] = {}
        self.next_person_id = 0
        self.max_missing_frames = max_missing_frames
        self.iou_threshold = iou_threshold
    
    def track(self, detections: List[Detection]) -> Dict[int, Detection]:
        """
        Отследить людей между кадрами
        
        Args:
            detections: Список обнаруженных людей
            
        Returns:
            Словарь {person_id: Detection}
        """
        # Увеличить счетчик пропущенных кадров для всех отслеживаемых людей
        for person in self.tracked_persons.values():
            person.increment_missing_frames()
        
        # Связать новые детекции с отслеживаемыми людьми
        matched_detections = set()
        matched_persons = set()
        
        for detection in detections:
            best_person_id = None
            best_iou = 0
            
            for person_id, person in self.tracked_persons.items():
                if person_id in matched_persons:
                    continue
                
                iou = self._calculate_iou(detection, person.detection)
                
                if iou > best_iou and iou > self.iou_threshold:
                    best_iou = iou
                    best_person_id = person_id
            
            if best_person_id is not None:
                # Обновить отслеживаемого человека
                self.tracked_persons[best_person_id].update(detection)
                matched_persons.add(best_person_id)
                matched_detections.add(id(detection))
            else:
                # Создать нового отслеживаемого человека
                new_person_id = self.next_person_id
                self.next_person_id += 1
                self.tracked_persons[new_person_id] = TrackedPerson(new_person_id, detection)
                matched_detections.add(id(detection))
        
        # Удалить людей, которые не были обнаружены слишком долго
        persons_to_remove = []
        for person_id, person in self.tracked_persons.items():
            if person.frames_without_detection > self.max_missing_frames:
                persons_to_remove.append(person_id)
        
        for person_id in persons_to_remove:
            del self.tracked_persons[person_id]
            logger.debug(f"Человек {person_id} удален из отслеживания")
        
        # Вернуть текущие детекции
        result = {}
        for person_id, person in self.tracked_persons.items():
            if person.frames_without_detection == 0:
                result[person_id] = person.detection
        
        logger.debug(f"Отслеживается {len(result)} людей")
        return result
    
    def _calculate_iou(self, detection1: Detection, detection2: Detection) -> float:
        """
        Вычислить IoU (Intersection over Union) между двумя детекциями
        
        Args:
            detection1: Первая детекция
            detection2: Вторая детекция
            
        Returns:
            IoU значение (0-1)
        """
        # Вычислить координаты пересечения
        x1_inter = max(detection1.x1, detection2.x1)
        y1_inter = max(detection1.y1, detection2.y1)
        x2_inter = min(detection1.x2, detection2.x2)
        y2_inter = min(detection1.y2, detection2.y2)
        
        # Если нет пересечения
        if x2_inter < x1_inter or y2_inter < y1_inter:
            return 0.0
        
        # Вычислить площадь пересечения
        inter_area = (x2_inter - x1_inter) * (y2_inter - y1_inter)
        
        # Вычислить площади детекций
        area1 = detection1.width * detection1.height
        area2 = detection2.width * detection2.height
        
        # Вычислить объединение
        union_area = area1 + area2 - inter_area
        
        # Вычислить IoU
        if union_area == 0:
            return 0.0
        
        iou = inter_area / union_area
        return iou
    
    def get_tracked_persons(self) -> Dict[int, TrackedPerson]:
        """Получить всех отслеживаемых людей"""
        return self.tracked_persons.copy()
    
    def reset(self):
        """Сбросить трекер"""
        self.tracked_persons.clear()
        self.next_person_id = 0
        logger.info("Трекер сброшен")
