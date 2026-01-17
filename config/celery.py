import os

from celery import Celery

# Установка переменной окружения для настроек Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Создание основного экземпляра Celery приложения
app = Celery("config")

# Загрузка настроек из конфигурации Django
app.config_from_object("django.conf:settings", namespace="CELERY")

# Автоматическое обнаружение задач в приложениях Django
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """
    Отладочная задача для проверки работы Celery.

    Args:
        self: Экземпляр задачи (привязанной задачи).

    Returns:
        None

    Примечание:
        Задача для проверки подключения Celery worker.
    """
    print(f"Request: {self.request!r}")
