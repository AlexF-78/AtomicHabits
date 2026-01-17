from django.apps import AppConfig


class HabitsConfig(AppConfig):
    """
    Конфигурационный класс для приложения 'habits'.

    Attributes:
        default_auto_field: Тип поля для автоинкрементных ID
        name: Имя приложения в проекте
        verbose_name: Человеко-читаемое название для админки
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "habits"
    verbose_name = "Привычки"
