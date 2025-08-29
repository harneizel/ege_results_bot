#!/bin/bash

# Настройки
LOCAL_DIR="/home/harneizel/PycharmProjects/ege_result_bot"                       # Локальная папка
REMOTE_SERVER="root@1.1.1.1"      # Сервер SSH (замените на свой)
PASSWD="123" # ssh пароль (замените на свой)
REMOTE_DIR="/usr/bin"    # Папка на сервере

set -e

# Загружаем файл на сервер
sshpass -p "$PASSWD" rsync -av --exclude '.venv' -e "ssh" "$LOCAL_DIR" "$REMOTE_SERVER":"$REMOTE_DIR"


if [ $? -eq 0 ]; then
    echo "Файлы успешно загружены. Перезапускаем серверное приложение..."

    # Подключаемся к серверу и запускаем приложение
    sshpass -p $PASSWD ssh "$REMOTE_SERVER" << EOF
        pkill -f "python"  # Останавливаем старую версию
        pkill -f 'python -m main'

        cd /usr/bin/ege_result_bot/                  # Переходим в папку
        if [ ! -d "venv" ]; then
            python3 -m venv venv
            echo "Виртуальное окружение создано."
        else
            echo "Виртуальное окружение уже существует."
        fi
        source venv/bin/activate
        playwright install
        playwright install-deps
        pip install -r requirements.txt

        nohup python -m main > main.log  2>&1
        echo "Приложение запущено!"

EOF
else
    echo "Ошибка загрузки файла. Проверьте подключение."
fi