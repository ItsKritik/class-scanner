"""
Классификация поведения учащихся
"""

import logging
from typing import Dict, List
from collections import defaultdict

from config import REST_DETECTION_TIME, REST_HEAD_THRESHOLD, DISTRACTION_ANGLE_THRESHOLD
from .pose_analyzer import Pose

logger = logging.getLogger(__name__)


class BehaviorState:
    """Состояние поведения человека"""
    
    ACTIVE = "active"
    REST = "rest"
    DISTRACTION = "distraction"


class PersonBehavior:
    """Класс для отслеживания поведения одного человека"""
    
    def __init__(self, person_id: int):
        """
        Инициализировать отслеживание поведения
        
        Args:
            person_id: ID человека
        """
        self.person_id = person_id
        self.current_state = BehaviorState.ACTIVE
        self.rest_counter = 0  # Счетчик времени отдыха
        self.last_state = BehaviorState.ACTIVE
    
    def update(self, pose: Pose) -> str:
        """
        Обновить состояние поведения
        
        Args:
            pose: Поза человека
            
        Returns:
            Текущее состояние поведения
        """
        if pose is None:
            self.current_state = BehaviorState.ACTIVE
            self.rest_counter = 0
            return self.current_state
        
        # Проверить отдых
        if self._is_resting(pose):
            self.rest_counter += 1
            if self.rest_counter >= REST_DETECTION_TIME:
                self.current_state = BehaviorState.REST
            else:
                self.current_state = BehaviorState.ACTIVE
        else:
            self.rest_counter = 0
            
            # Проверить отвлечение
            if self._is_distracted(pose):
                self.current_state = BehaviorState.DISTRACTION
            else:
                self.current_state = BehaviorState.ACTIVE
        
        return self.current_state
    
    def _is_resting(self, pose: Pose) -> bool:
        """
        Проверить, отдыхает ли человек
        
        Args:
            pose: Поза человека
            
        Returns:
            True если человек отдыхает
        """
        # Проверить видимость ключевых точек
        if not pose.is_visible(Pose.NOSE) or not pose.is_visible(Pose.LEFT_SHOULDER):
            return False
        
        # Получить координаты
        nose = pose.get_keypoint(Pose.NOSE)
        left_shoulder = pose.get_keypoint(Pose.LEFT_SHOULDER)
        right_shoulder = pose.get_keypoint(Pose.RIGHT_SHOULDER)
        
        if nose is None or left_shoulder is None or right_shoulder is None:
            return False
        
        # Вычислить среднюю высоту плеч
        avg_shoulder_y = (left_shoulder.y + right_shoulder.y) / 2
        
        # Проверить, находится ли голова ниже плеч
        if nose.y > avg_shoulder_y + REST_HEAD_THRESHOLD:
            return True
        
        return False
    
    def _is_distracted(self, pose: Pose) -> bool:
        """
        Проверить, отвлекается ли человек
        
        Args:
            pose: Поза человека
            
        Returns:
            True если человек отвлекается
        """
        # Проверить видимость ключевых точек
        if not pose.is_visible(Pose.LEFT_SHOULDER) or not pose.is_visible(Pose.RIGHT_SHOULDER):
            return False
        
        # Получить координаты плеч
        left_shoulder = pose.get_keypoint(Pose.LEFT_SHOULDER)
        right_shoulder = pose.get_keypoint(Pose.RIGHT_SHOULDER)
        
        if left_shoulder is None or right_shoulder is None:
            return False
        
        # Вычислить угол поворота корпуса
        # Если плечи сильно смещены по горизонтали - человек повернулся
        shoulder_diff = abs(left_shoulder.x - right_shoulder.x)
        
        # Если разница координат > порога - отвлечение
        if shoulder_diff > DISTRACTION_ANGLE_THRESHOLD / 100:
            return True
        
        # Проверить руки у лица (телефон)
        if pose.is_visible(Pose.LEFT_WRIST) and pose.is_visible(Pose.NOSE):
            left_wrist = pose.get_keypoint(Pose.LEFT_WRIST)
            nose = pose.get_keypoint(Pose.NOSE)
            
            if left_wrist and nose:
                # Если рука близко к лицу
                distance = pose.get_distance(Pose.LEFT_WRIST, Pose.NOSE)
                if distance < 0.2:  # Близко к лицу
                    return True
        
        if pose.is_visible(Pose.RIGHT_WRIST) and pose.is_visible(Pose.NOSE):
            right_wrist = pose.get_keypoint(Pose.RIGHT_WRIST)
            nose = pose.get_keypoint(Pose.NOSE)
            
            if right_wrist and nose:
                # Если рука близко к лицу
                distance = pose.get_distance(Pose.RIGHT_WRIST, Pose.NOSE)
                if distance < 0.2:  # Близко к лицу
                    return True
        
        return False


class BehaviorClassifier:
    """Классификатор поведения"""
    
    def __init__(self):
        """Инициализировать классификатор"""
        logger.info("Инициализация классификатора поведения")
        self.person_behaviors: Dict[int, PersonBehavior] = {}
    
    def classify(self, person_id: int, pose: Pose) -> str:
        """
        Классифицировать поведение человека
        
        Args:
            person_id: ID человека
            pose: Поза человека
            
        Returns:
            Тип поведения: 'active', 'rest', 'distraction'
        """
        # Создать отслеживание для нового человека
        if person_id not in self.person_behaviors:
            self.person_behaviors[person_id] = PersonBehavior(person_id)
        
        # Обновить состояние
        behavior = self.person_behaviors[person_id]
        state = behavior.update(pose)
        
        logger.debug(f"Человек {person_id}: {state}")
        return state
    
    def classify_batch(self, poses: List[Pose]) -> List[str]:
        """
        Классифицировать поведение нескольких людей
        
        Args:
            poses: Список поз
            
        Returns:
            Список типов поведения
        """
        behaviors = []
        for i, pose in enumerate(poses):
            behavior = self.classify(i, pose)
            behaviors.append(behavior)
        return behaviors
    
    def get_person_state(self, person_id: int) -> str:
        """Получить текущее состояние человека"""
        if person_id in self.person_behaviors:
            return self.person_behaviors[person_id].current_state
        return BehaviorState.ACTIVE
    
    def reset_person(self, person_id: int):
        """Сбросить состояние человека"""
        if person_id in self.person_behaviors:
            del self.person_behaviors[person_id]
            logger.debug(f"Состояние человека {person_id} сброшено")
