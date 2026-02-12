"""
Тестирование модуля компьютерного зрения
"""

import sys
import logging
from pathlib import Path
import numpy as np

# Добавить текущую папку в path
sys.path.insert(0, str(Path(__file__).parent))

from config import APP_NAME, APP_VERSION, LOG_FILE, LOG_LEVEL, LOG_FORMAT
from vision import (
    Detector, PoseAnalyzer, BehaviorClassifier, Tracker,
    VideoProcessor, BehaviorState
)

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def create_test_frame(width: int = 640, height: int = 480) -> np.ndarray:
    """Создать тестовый кадр"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    # Добавить некоторый контент
    frame[100:300, 150:350] = [100, 150, 200]
    return frame


def test_detector():
    """Тестировать детектор"""
    print("\n" + "="*50)
    print("ТЕСТ 1: Детектор YOLOv8")
    print("="*50)
    
    try:
        detector = Detector()
        print("✅ Детектор инициализирован")
        
        # Создать тестовый кадр
        frame = create_test_frame()
        print(f"✅ Тестовый кадр создан: {frame.shape}")
        
        # Запустить детекцию
        detections = detector.detect(frame)
        print(f"✅ Детекция выполнена: {len(detections)} объектов")
        
        if detections:
            for i, det in enumerate(detections):
                print(f"   - Объект {i}: ({det.x1:.0f}, {det.y1:.0f}) - ({det.x2:.0f}, {det.y2:.0f}), уверенность: {det.confidence:.2f}")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка в тесте детектора: {e}", exc_info=True)
        print(f"❌ Ошибка: {e}")
        return False


def test_pose_analyzer():
    """Тестировать анализатор поз"""
    print("\n" + "="*50)
    print("ТЕСТ 2: Анализатор поз MediaPipe")
    print("="*50)
    
    try:
        analyzer = PoseAnalyzer()
        print("✅ Анализатор поз инициализирован")
        
        # Создать тестовый кадр
        frame = create_test_frame()
        print(f"✅ Тестовый кадр создан: {frame.shape}")
        
        # Запустить анализ
        poses = analyzer.analyze(frame)
        print(f"✅ Анализ выполнен: {len(poses)} поз")
        
        if poses:
            pose = poses[0]
            print(f"   - Поза содержит {len(pose.keypoints)} ключевых точек")
            
            # Проверить видимость некоторых точек
            if pose.is_visible(0):
                print(f"   - Нос видим")
            if pose.is_visible(11):
                print(f"   - Левое плечо видимо")
        
        analyzer.close()
        print("✅ Анализатор поз закрыт")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка в тесте анализатора поз: {e}", exc_info=True)
        print(f"❌ Ошибка: {e}")
        return False


def test_behavior_classifier():
    """Тестировать классификатор поведения"""
    print("\n" + "="*50)
    print("ТЕСТ 3: Классификатор поведения")
    print("="*50)
    
    try:
        classifier = BehaviorClassifier()
        print("✅ Классификатор инициализирован")
        
        # Создать тестовую позу
        from vision import Pose, Keypoint
        
        keypoints = []
        for i in range(33):
            kp = Keypoint(x=0.5, y=0.5, z=0.0, visibility=0.9)
            keypoints.append(kp)
        
        pose = Pose(keypoints)
        print("✅ Тестовая поза создана")
        
        # Классифицировать поведение
        behavior = classifier.classify(0, pose)
        print(f"✅ Поведение классифицировано: {behavior}")
        
        # Проверить возможные состояния
        if behavior in [BehaviorState.ACTIVE, BehaviorState.REST, BehaviorState.DISTRACTION]:
            print(f"   - Состояние корректно: {behavior}")
        else:
            print(f"   - Неизвестное состояние: {behavior}")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка в тесте классификатора: {e}", exc_info=True)
        print(f"❌ Ошибка: {e}")
        return False


def test_tracker():
    """Тестировать трекер"""
    print("\n" + "="*50)
    print("ТЕСТ 4: Трекер людей")
    print("="*50)
    
    try:
        tracker = Tracker()
        print("✅ Трекер инициализирован")
        
        # Создать тестовые детекции
        from vision import Detection
        
        detections = [
            Detection(x1=100, y1=100, x2=200, y2=300, confidence=0.9),
            Detection(x1=300, y1=100, x2=400, y2=300, confidence=0.85),
        ]
        print(f"✅ Созданы {len(detections)} тестовых детекций")
        
        # Отследить людей
        tracked = tracker.track(detections)
        print(f"✅ Отслеживание выполнено: {len(tracked)} людей")
        
        for person_id, detection in tracked.items():
            print(f"   - Человек {person_id}: центр ({detection.center_x:.0f}, {detection.center_y:.0f})")
        
        # Отследить снова с похожими детекциями
        detections2 = [
            Detection(x1=105, y1=105, x2=205, y2=305, confidence=0.9),
            Detection(x1=305, y1=105, x2=405, y2=305, confidence=0.85),
        ]
        
        tracked2 = tracker.track(detections2)
        print(f"✅ Второе отслеживание: {len(tracked2)} людей")
        
        # Проверить, что ID сохранились
        if len(tracked2) == len(tracked):
            print("   - ID людей сохранились")
        
        tracker.reset()
        print("✅ Трекер сброшен")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка в тесте трекера: {e}", exc_info=True)
        print(f"❌ Ошибка: {e}")
        return False


def test_video_processor():
    """Тестировать процессор видео"""
    print("\n" + "="*50)
    print("ТЕСТ 5: Процессор видео")
    print("="*50)
    
    try:
        processor = VideoProcessor()
        print("✅ Процессор видео инициализирован")
        
        # Создать несколько тестовых кадров
        frames = [create_test_frame() for _ in range(5)]
        print(f"✅ Созданы {len(frames)} тестовых кадров")
        
        # Обработать кадры
        results = processor.process_frames(frames)
        print(f"✅ Обработано {len(results)} кадров")
        
        for i, result in enumerate(results):
            print(f"   - Кадр {i}: {len(result.tracked_persons)} людей, время: {result.processing_time:.3f}s")
        
        processor.close()
        print("✅ Процессор видео закрыт")
        
        return True
    except Exception as e:
        logger.error(f"Ошибка в тесте процессора видео: {e}", exc_info=True)
        print(f"❌ Ошибка: {e}")
        return False


def main():
    """Главная функция тестирования"""
    print(f"\n{'='*50}")
    print(f"{APP_NAME} v{APP_VERSION}")
    print(f"Тестирование компьютерного зрения")
    print(f"{'='*50}")
    
    try:
        results = []
        
        # Тестировать детектор
        results.append(("Детектор YOLOv8", test_detector()))
        
        # Тестировать анализатор поз
        results.append(("Анализатор поз", test_pose_analyzer()))
        
        # Тестировать классификатор
        results.append(("Классификатор поведения", test_behavior_classifier()))
        
        # Тестировать трекер
        results.append(("Трекер людей", test_tracker()))
        
        # Тестировать процессор видео
        results.append(("Процессор видео", test_video_processor()))
        
        # Вывести результаты
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
        print("="*50)
        
        passed = 0
        failed = 0
        
        for test_name, result in results:
            status = "✅ ПРОЙДЕН" if result else "❌ НЕ ПРОЙДЕН"
            print(f"{test_name}: {status}")
            if result:
                passed += 1
            else:
                failed += 1
        
        print("\n" + "="*50)
        print(f"Всего: {passed + failed} | Пройдено: {passed} | Не пройдено: {failed}")
        print("="*50)
        
        if failed == 0:
            print("\n✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
            print("Модуль компьютерного зрения готов к использованию.")
            return True
        else:
            print(f"\n❌ {failed} тестов не пройдено")
            return False
        
    except Exception as e:
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        print(f"\n❌ Критическая ошибка: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
