import re
import time
import winreg
import requests
from pathlib import Path


def read_reg(hkey, subkey = r"", element =""):
    try:
        key = winreg.OpenKeyEx(hkey, subkey)
        value = winreg.QueryValueEx(key, element)
        if key:
            winreg.CloseKey(key)
        return value[0]
    except Exception:
        print("Steam не установлен на ПК")
        return None


def get_steam_path():
        path_for_wow6432 = str(read_reg(hkey= winreg.HKEY_LOCAL_MACHINE, subkey=r"SOFTWARE\Wow6432Node\Valve\Steam", element="InstallPath")) + r"\logs\content_log.txt"
        if path_for_wow6432:
            return path_for_wow6432
        path_for_else = str(read_reg(hkey= winreg.HKEY_LOCAL_MACHINE, subkey=r"SOFTWARE\Valve\Steam", element="InstallPath")) + r"\logs\content_log.txt"
        return path_for_else

def get_game_name(app_id):
    url = f"https://store.steampowered.com/api/appdetails/?appids={app_id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()[app_id]["data"]["name"]
    return "[имя не определено]"


def parse_new_data(data):
    lines = data.split("\n")
    last_app_id = ""
    game_name = ""
    new_data = ""
    for line in lines:
        app_id_pattern = re.compile(r"AppID\s+(\d+)")
        app_id_match = app_id_pattern.search(line)
        if app_id_match and last_app_id != app_id_match.group(1):
            last_app_id = app_id_match.group(1)
            game_name = get_game_name(app_id_match.group(1))

        speed_pattern = re.compile(r"([\d.]+)\s*(Kbps|Mbps)")
        speed_match = speed_pattern.search(line)
        if speed_match:
            new_data += f"{game_name} скачивается/обновляется. Скорость: {speed_match.group(0)}\n"

        status_update_pattern = re.compile(r"Update Started")
        status_suspend_pattern = re.compile(r"(Suspended)")
        status_installed_pattern = re.compile(r"Fully Installed")
        status_running_pattern = re.compile(r"App Running")
        status_update_match = status_update_pattern.search(line)
        status_suspend_match = status_suspend_pattern.search(line)
        status_installed_match = status_installed_pattern.search(line)
        status_running_match = status_running_pattern.search(line)

        if status_update_match and not status_suspend_match:
            new_data += f"Загрузка {game_name} началась или продолжилась в {line[1:20]}\n"
        if status_suspend_match:
            new_data += f"Загрузка {game_name} остановилась в {line[1:20]}\n"
        if status_installed_match and not status_running_match:
            new_data += f"Загрузка {game_name} завершилась в {line[1:20]}\n"
        if status_running_match:
            new_data += f"Игра {game_name} запущена в {line[1:20]}\n"

    return new_data


def check_steam(file_path):
    start_time = time.time()
    last_size = 0
    while time.time() - start_time < 60 * 5 + 1:
        try:
            current_size = file_path.stat().st_size
        except FileNotFoundError:
            print("Лог не найден")
            break

        if current_size > last_size:
            with file_path.open("r") as file:
                file.seek(last_size)
                new_data = file.read()
                if new_data != "":
                    last_size = current_size

                    print(parse_new_data(new_data))

            if current_size < last_size:
                last_size = 0

        time.sleep(60)
        print("60 секунд прошло")


if __name__ == "__main__":
    content_log_path = get_steam_path()
    if content_log_path:
        check_steam(Path(content_log_path))
