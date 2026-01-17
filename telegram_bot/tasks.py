import logging
from datetime import datetime, timedelta

import requests
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from habits.models import Habit

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, message: str) -> bool:
    """
    Отправляет сообщение в Telegram
    """
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не настроен")
        return False

    try:
        url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}

        response = requests.post(url, json=data, timeout=10)
        response.raise_for_status()

        logger.info(f"Сообщение отправлено в Telegram чат {chat_id}")
        return True

    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка отправки Telegram сообщения: {e}")
        return False
    except Exception as e:
        logger.error(f"Непредвиденная ошибка при отправке в Telegram: {e}")
        return False


@shared_task
def send_habit_reminder(habit_id: int):
    """
    Отправляет напоминание о привычке
    """
    try:
        habit = Habit.objects.get(id=habit_id)
        user = habit.user

        if not user.telegram_chat_id:
            logger.warning(f"У пользователя {user.email} не указан telegram_chat_id")
            return False

        message = (
            f" <b>Напоминание о привычке</b>\n\n"
            f" <b>Действие:</b> {habit.action}\n"
            f" <b>Место:</b> {habit.place}\n"
            f" <b>Время:</b> {habit.time.strftime('%H:%M')}\n"
            f" <b>Время на выполнение:</b> {habit.duration} секунд\n"
        )

        if habit.reward:
            message += f" <b>Вознаграждение:</b> {habit.reward}\n"
        elif habit.related_habit:
            message += f" <b>Связанная привычка:</b> {habit.related_habit.action}\n"

        success = send_telegram_message(user.telegram_chat_id, message)
        return success

    except Habit.DoesNotExist:
        logger.error(f"Привычка с ID {habit_id} не найдена")
        return False
    except Exception as e:
        logger.error(f"Ошибка при отправке напоминания: {e}")
        return False


@shared_task
def check_and_send_habit_reminders():
    """
    Проверяет привычки, которые нужно выполнить, и отправляет напоминания.
    Запускается периодически (например, каждые 30 минут)
    """
    now = timezone.localtime(timezone.now())
    current_time = now.time()

    # Ищем привычки, которые нужно выполнить в ближайшие 30 минут
    start_time = (
        datetime.combine(datetime.today(), current_time) - timedelta(minutes=15)
    ).time()
    end_time = (
        datetime.combine(datetime.today(), current_time) + timedelta(minutes=15)
    ).time()

    habits = Habit.objects.filter(
        time__range=(start_time, end_time), user__telegram_chat_id__isnull=False
    )

    logger.info(f"Найдено привычек для проверки: {habits.count()}")
    reminders_sent = 0

    for habit in habits:
        # Проверяет, что у пользователя есть настроенный Telegram chat ID для отправки напоминания
        if habit.user.telegram_chat_id:
            send_habit_reminder.delay(habit.id)
            reminders_sent += 1
            logger.info(f"Запланировано напоминание для привычки {habit.id}")

    return f"Запланировано {reminders_sent} напоминаний"


@shared_task
def send_telegram_test_message(chat_id: str):
    """
    Тестовая задача для отправки сообщения в Telegram
    """
    message = (
        " <b>Тестовое сообщение от Atomic Habits</b>\n\n"
        "Бот успешно настроен и готов отправлять напоминания о привычках!\n\n"
        "Теперь вы будете получать уведомления о своих привычках в указанное время."
    )

    success = send_telegram_message(chat_id, message)
    return success
