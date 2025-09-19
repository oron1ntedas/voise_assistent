import asyncio
import config
import re
import datetime
import webbrowser
import threading
import os
# import logging
import time
import win32api
import win32con
from micro import Microfon
from rapidfuzz import fuzz
import sys
import winsound

# Настройка логирования
# logging.basicConfig(filename='assistant.log', level=logging.DEBUG, format='%(asctime)s - %(message)s')

print(f"{config.VA_NAME} начал свою работу ...")

mc = Microfon(model_path="D:/programming/6 sem/TOR/lab4/vosk-model-small-ru-0.22")

def filter_cmd(raw_voice: str):

    cmd = raw_voice.lower()
    pattern = r'\b(' + '|'.join(config.VA_ALIAS + config.VA_TBR) + r')\b'
    cmd = re.sub(pattern, '', cmd).strip()
    # logging.debug(f"Отфильтрованная команда: {cmd}")
    return cmd

def recognize_cmd(cmd: str):
    rc = {'cmd': '', 'percent': 0}
    for c, v in config.VA_CMD_LIST.items():
        for x in v:
            vrt = fuzz.ratio(cmd, x)
            if vrt > rc['percent'] and vrt > 70:
                rc['cmd'] = c
                rc['percent'] = vrt
    # logging.debug(f"Распознанная команда: {rc}")
    return rc

# def check_supported_orientations():
#     """Проверка поддерживаемых ориентаций дисплея."""
#     supported = []
#     device = win32api.EnumDisplayDevices()
#     dm = win32api.EnumDisplaySettings(device.DeviceName, win32con.ENUM_CURRENT_SETTINGS)
#     for angle in [0, 90, 180, 270]:
#         dm.DisplayOrientation = angle // 90
#         result = win32api.ChangeDisplaySettings(dm, win32con.CDS_TEST)
#         if result == win32con.DISP_CHANGE_SUCCESSFUL:
#             supported.append(angle)
#         logging.debug(f"Тест угла {angle}°: {'поддерживается' if result == win32con.DISP_CHANGE_SUCCESSFUL else f'ошибка, код {result}'}")
#     return supported

def execute_cmd(cmd: str, microfon: Microfon):
    def run_cmd():
        if cmd == 'help':
            print("Доступные команды:")
            print("- 'Время' - вывод времени")
            print("- 'Открой браузер' - открытие браузера")
            print("- 'Сальто' - поворот экрана")
            print("- '?????' - секретная команда")
            print("- 'Стоп' - завершение программы")
        elif cmd == 'ctime':
            now = datetime.datetime.now()
            print(f"Сейчас {now.hour}:{now.minute}:{now.second}")
        elif cmd == 'open_browser':
            print("Открываю браузер...")
            chrome_path = 'D:/zen/zen.exe %s'
            webbrowser.get(chrome_path).open("http://python.org")
        elif cmd== 'lab_done':
            print("Поздравляю! Так держать!")
            try:
                sound_path = os.path.join(os.path.dirname(__file__), "lab_done.wav")
                if not os.path.exists(sound_path):
                    raise FileNotFoundError(f"Файл звука не найден: {sound_path}")
                winsound.PlaySound(sound_path, winsound.SND_FILENAME)
                # logging.debug("Звук проигран")
            except Exception as e:
                # logging.error(f"Ошибка проигрывания звука: {e}")
                print(f"Ошибка проигрывания звука: {e}", file=sys.stderr)
        elif cmd == 'salto':
            print("Выполняю сальто экрана...")
            # logging.debug("Начало поворота экрана")
            try:
                device = win32api.EnumDisplayDevices()
                dm = win32api.EnumDisplaySettings(device.DeviceName, win32con.ENUM_CURRENT_SETTINGS)
                # logging.debug(f"Текущая ориентация: {dm.DisplayOrientation * 90}°")
                # Проверка поддерживаемых ориентаций
                # supported = check_supported_orientations()
                # logging.debug(f"Поддерживаемые ориентации: {[angle for angle in supported]}")
                # Используем только 0° и 180°, так как 90° и 270° не поддерживаются
                angles = [0, 180, 0]  # Альбомная -> Альбомная (перевернутая) -> Альбомная
                for angle in angles:
                    dm.DisplayOrientation = angle // 90
                    result = win32api.ChangeDisplaySettings(dm, 0)
                    # if result == win32con.DISP_CHANGE_SUCCESSFUL:
                    #     logging.debug(f"Успешно установлен угол: {angle}°")
                    # else:
                    #     logging.debug(f"Ошибка установки угла {angle}°: код {result}")
                    time.sleep(1.5)  # Задержка для стабильности
            except Exception as e:
                # logging.error(f"Ошибка поворота экрана: {e}")
                print(f"Ошибка поворота экрана: {e}", file=sys.stderr)
            print('Микрофон активен, говорите...')
        elif cmd == 'stop':
            print("Завершаю работу...")
            # logging.debug("Выполняется команда stop")
            microfon._cleanup()  # Очистка ресурсов перед завершением
            os._exit(0)  # Принудительное завершение процесса

    thread = threading.Thread(target=run_cmd)
    thread.start()

async def va_respond(voice: str):
    # logging.debug(f"Распознанный текст: {voice}")
    if any(alias in voice.lower() for alias in config.VA_ALIAS):
        cmd = recognize_cmd(filter_cmd(voice))
        if cmd['cmd'] in config.VA_CMD_LIST.keys():
            print(voice)
            # print(f"Выполняю: {cmd['cmd']}")
            execute_cmd(cmd['cmd'], mc)
        # else:
        #     print(f"Команда не распознана: {voice}")

async def main():
    try:
        await mc.va_listen(va_respond)
    except Exception as e:
        print(f"Ошибка в главном цикле: {e}", file=sys.stderr)
        # logging.error(f"Ошибка в главном цикле: {e}")
        mc._cleanup()

# Запуск асинхронного цикла
if __name__ == "__main__":
    asyncio.run(main())