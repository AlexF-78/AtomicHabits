Atomic Habits - Трекер привычек
API для веб-приложения по трекингу привычек.

 Быстрый старт
1. Клонируйте проект
bash
git clone <ваш-репозиторий>
cd <папка-проекта>
2. Установите зависимости
bash
pip install -r requirements.txt
3. Настройте окружение
bash
# Скопируйте шаблон настроек
cp .env.sample .env

# Откройте .env и заполните:
# - SECRET_KEY (сгенерируйте команду ниже)
# - Настройки базы данных
# - Telegram токен (получите у @BotFather)
Сгенерируйте SECRET_KEY:

bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
4. Настройте базу данных
bash
# Создайте базу PostgreSQL
createdb atomichabits

# Примените миграции
python manage.py migrate
5. Создайте администратора
bash
python manage.py createsuperuser
6. Запустите сервер
bash
python manage.py runserver
Теперь API доступен по адресу: http://127.0.0.1:8000/

Что нужно для работы
1. PostgreSQL
Установите PostgreSQL и создайте базу данных:

bash
sudo apt-get install postgresql  # для Ubuntu
createdb atomichabits
2. Redis (для уведомлений)
bash
sudo apt-get install redis  # для Ubuntu
redis-server
3. Telegram бот
Найдите @BotFather в Telegram

Создайте бота: /newbot

Получите токен

Добавьте в .env: TELEGRAM_BOT_TOKEN=ваш_токен

Основные возможности API
Регистрация и вход
POST /api/users/register/ - регистрация

POST /api/users/login/ - вход (получите токен)

Привычки
GET /api/habits/ - мои привычки

POST /api/habits/ - создать привычку

PUT /api/habits/{id}/ - изменить привычку

DELETE /api/habits/{id}/ - удалить привычку

Публичные привычки
GET /api/public-habits/ - просмотр чужих привычек (только чтение)

Telegram
POST /api/telegram/set-telegram-chat-id/ - привязать Telegram

Документация API
После запуска сервера:

Swagger: http://127.0.0.1:8000/swagger/

ReDoc: http://127.0.0.1:8000/redoc/

Уведомления в Telegram
Настройка уведомлений:
Запустите Redis: redis-server

Запустите Celery (в отдельном окне):

bash
celery -A config worker --loglevel=info --pool=solo
Запустите планировщик (еще одно окно):

bash
celery -A config beat --loglevel=info
Как привязать Telegram:
Найдите своего бота в Telegram

Отправьте любое сообщение

Используйте API для привязки chat_id

Тестирование
bash
# Запустите все тесты
python manage.py test

# Проверьте покрытие кода
coverage run manage.py test
coverage report

# Проверьте стиль кода
flake8 . 
Структура проекта
text
├── habits/          # Привычки (основное приложение)
├── users/           # Пользователи и авторизация
├── telegram_bot/    # Уведомления в Telegram
├── config/          # Настройки Django
├── .env             # Пароли и ключи (НЕ добавляйте в git!)
├── .env.sample      # Шаблон настроек
└── pyproject.toml   # Зависимости
 Важные правила для привычек
Нельзя одновременно указывать и связанную привычку, и вознаграждение

Время выполнения - не больше 120 секунд

Связанная привычка должна быть "приятной"

Приятная привычка не может иметь награды или связанных привычек

Повторять можно не реже, чем раз в 7 дней
