import re
import time
from pathlib import Path

import requests

# TODO: понять, всегда ли этот файл находится в этой папке
FILE_PATH = Path("C:\\Program Files (x86)\\Steam\\logs\\content_log.txt")
TEST_FILE_PATH = Path("C:\\Users\\loki\\Desktop\\uuu.txt")

def get_game_name(id):
    url = f"https://store.steampowered.com/api/appdetails/?appids={id}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()[id]["data"]["name"]
    return response.json()

def parce_new_data(data):
    lines = data.split("\n")
    last_app_id = ""
    for line in lines:
        app_id_pattern = re.compile(r"AppID\s+(\d+)")
        app_id_match = app_id_pattern.search(line)
        if app_id_match and last_app_id != app_id_match.group(1):
            last_app_id = app_id_match.group(1)
            print("Обновление статуса игры:", get_game_name(app_id_match.group(1)))

        speed_pattern = re.compile(r"([\d.]+)\s*(Kbps|Mbps)")
        speed_match = speed_pattern.search(line)
        if speed_match:
            print("Скорость: ", speed_match.group(0))

        status_update_pattern = re.compile(r"Update Started")
        status_suspend_pattern = re.compile(r"(Suspended)")
        status_update_match = status_update_pattern.search(line)
        status_suspend_match = status_suspend_pattern.search(line)
        if status_update_match and not status_suspend_match:
            print("Загрузка началась или продолжилась в", line[1:20])

        if status_suspend_match:
            print("Загрузка остановилась в", line[1:20])

def check_steam():
    last_size = 0
    print("Starting...")
    while True:
        try:
            current_size = FILE_PATH.stat().st_size

            if current_size > last_size:
                with FILE_PATH.open("r") as file:
                    file.seek(last_size)
                    new_data = file.read()
                    if new_data != "":
                        last_size = current_size

                        parce_new_data(new_data)

            if current_size < last_size:
                last_size = 0

        except FileNotFoundError:
            print("no log file found")
            break

        time.sleep(5)
        print("5 seconds passed")

if __name__ == '__main__':
    check_steam()
