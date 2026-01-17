from django.core.management.base import BaseCommand
from django_celery_beat.models import IntervalSchedule, PeriodicTask


class Command(BaseCommand):
    """Команда для настройки периодических задач Celery.

    Создает интервал 30 минут и периодическую задачу для проверки привычек.
    Задача будет запускаться каждые 30 минут для отправки напоминаний.
    """

    help = "Настройка периодических задач для Celery"

    def handle(self, *args, **options):
        """
        Основной метод выполнения команды.

        Создает:
        1. Интервал выполнения 30 минут
        2. Периодическую задачу проверки привычек
        """

        # Создаем интервал 30 минут
        schedule_30_min, created = IntervalSchedule.objects.get_or_create(
            every=30,
            period=IntervalSchedule.MINUTES,
        )

        if created:
            self.stdout.write(self.style.SUCCESS("Создан интервал 30 минут"))
        else:
            self.stdout.write(self.style.WARNING("Интервал 30 минут уже существует"))

        # Создаем периодическую задачу проверки привычек
        task_check_habits, created = PeriodicTask.objects.get_or_create(
            name="Проверка привычек для напоминаний",
            task="telegram_bot.tasks.check_and_send_habit_reminders",
            interval=schedule_30_min,
            defaults={
                "description": "Проверяет привычки, которые нужно выполнить, и отправляет напоминания",
                "enabled": True,
            },
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS("Создана периодическая задача проверки привычек")
            )
        else:
            self.stdout.write(
                self.style.WARNING("Задача проверки привычек уже существует")
            )

        self.stdout.write(self.style.SUCCESS("Периодические задачи настроены"))
        self.stdout.write(
            self.style.NOTICE(
                "Для запуска периодических задач выполните:\n"
                "1. celery -A config beat -l info\n"
                "2. celery -A config worker -l info"
            )
        )
