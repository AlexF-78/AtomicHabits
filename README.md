# AtomicHabits

Приложение для отслеживания привычек

## Технологии
- Python 3.11+
- Django 4.2+
- Django REST Framework
- PostgreSQL
- JWT аутентификация

## Установка
1. Клонировать репозиторий
2. Создать виртуальное окружение: `python -m venv venv`
3. Активировать: `venv\Scripts\activate`
4. Установить зависимости: `pip install -r requirements.txt`
5. Скопировать `.env.example` в `.env` и настроить
6. Выполнить миграции: `python manage.py migrate`
7. Запустить сервер: `python manage.py runserver`

## Структура проекта
- `config/` - настройки Django
- `habits/` - основное приложение привычек
- `users/` - приложение пользователей
"@ | Out-File README.md -Encoding UTF8