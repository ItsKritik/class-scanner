"""
Скрипт для сборки EXE файла с помощью PyInstaller
"""

import os
import sys
import shutil
from pathlib import Path

# Параметры сборки
APP_NAME = "ClassMonitorAI"
VERSION = "1.0.0"
MAIN_FILE = "main.py"
ICON_FILE = "assets/icons/app_icon.ico"

def build_exe():
    """Собрать EXE файл"""
    
    print("="*60)
    print(f"Сборка {APP_NAME} v{VERSION}")
    print("="*60)
    
    # Проверить наличие PyInstaller
    try:
        import PyInstaller
        print("✅ PyInstaller найден")
    except ImportError:
        print("❌ PyInstaller не установлен")
        print("Установите: pip install pyinstaller")
        return False
    
    # Проверить наличие main.py (может быть в текущей папке или родительской)
    main_file = MAIN_FILE
    if not os.path.exists(main_file):
        # Попробовать найти в родительской папке
        parent_main = os.path.join("..", MAIN_FILE)
        if os.path.exists(parent_main):
            main_file = parent_main
        else:
            # Попробовать найти в текущей папке (если скрипт запущен из родительской)
            current_dir_main = os.path.join(os.path.basename(os.getcwd()), MAIN_FILE)
            if os.path.exists(current_dir_main):
                main_file = current_dir_main
            else:
                print(f"❌ Файл {MAIN_FILE} не найден")
                return False
    
    print(f"✅ Файл {main_file} найден")
    
    # Проверить наличие иконки
    icon_arg = ""
    if os.path.exists(ICON_FILE):
        icon_arg = f"--icon={ICON_FILE}"
        print(f"✅ Иконка найдена: {ICON_FILE}")
    else:
        print(f"⚠️  Иконка не найдена: {ICON_FILE}")
    
    # Команда для сборки с поддержкой torch и других бинарных зависимостей
    cmd = (
        f"pyinstaller "
        f"--onefile "
        f"--windowed "
        f"--name={APP_NAME} "
        f"--add-data=assets:assets "
        f"--add-data=data:data "
        f"--collect-all=torch "
        f"--collect-all=torchvision "
        f"--collect-all=cv2 "
        f"--collect-all=mediapipe "
        f"--hidden-import=torch "
        f"--hidden-import=torchvision "
        f"--hidden-import=cv2 "
        f"--hidden-import=mediapipe "
        f"{icon_arg} "
        f"{main_file}"
    )
    
    print("\n" + "="*60)
    print("Команда сборки:")
    print(cmd)
    print("="*60 + "\n")
    
    # Выполнить сборку
    print("Начинаю сборку...")
    result = os.system(cmd)
    
    if result == 0:
        print("\n" + "="*60)
        print("✅ СБОРКА УСПЕШНА!")
        print("="*60)
        print(f"\nEXE файл находится в папке: dist/{APP_NAME}.exe")
        print("\nДля запуска приложения:")
        print(f"  dist/{APP_NAME}.exe")
        return True
    else:
        print("\n" + "="*60)
        print("❌ ОШИБКА ПРИ СБОРКЕ")
        print("="*60)
        return False


def cleanup():
    """Очистить временные файлы"""
    print("\nОчистка временных файлов...")
    
    # Удалить папки
    for folder in ["build", "__pycache__", ".pytest_cache"]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"✅ Удалена папка: {folder}")
    
    # Удалить файлы
    for file in ["*.spec"]:
        for f in Path(".").glob(file):
            os.remove(f)
            print(f"✅ Удален файл: {f}")


def main():
    """Главная функция"""
    
    # Проверить аргументы командной строки
    if len(sys.argv) > 1:
        if sys.argv[1] == "--clean":
            cleanup()
            return
        elif sys.argv[1] == "--help":
            print("Использование: python build_exe.py [опции]")
            print("\nОпции:")
            print("  --clean    Очистить временные файлы")
            print("  --help     Показать эту справку")
            return
    
    # Собрать EXE
    success = build_exe()
    
    # Очистить временные файлы
    if success:
        cleanup()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
