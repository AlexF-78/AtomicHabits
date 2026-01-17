from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .validators import (
    PeriodicityValidator,
    PleasantHabitValidator,
    RelatedHabitIsPleasantValidator,
    RelatedHabitRewardValidator,
)

# Получение кастомной модели пользователя
User = get_user_model()


class Habit(models.Model):
    """
    Модель привычки пользователя.

    Хранит информацию о привычках пользователей, включая:
    - Основные параметры (место, время, действие)
    - Связанные привычки и вознаграждения
    - Настройки периодичности и публичности

    Attributes:
        user: Владелец привычки
        place: Место выполнения привычки
        time: Время выполнения (время суток)
        action: Описание действия привычки
        is_pleasant: Флаг приятной привычки
        related_habit: Связанная полезная привычка
        periodicity: Периодичность выполнения (дни)
        reward: Вознаграждение за выполнение
        duration: Продолжительность выполнения (секунды)
        is_public: Флаг публичной привычки
        created_at: Дата создания записи
        updated_at: Дата последнего обновления
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, verbose_name="Место выполнения")
    time = models.TimeField(verbose_name="Время выполнения")
    action = models.CharField(max_length=500, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False, verbose_name="Признак приятной привычки"
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="related_habits",
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveIntegerField(
        default=1,
        verbose_name="Периодичность (в днях)",
        help_text="Через сколько дней повторять привычку (от 1 до 7)",
    )
    reward = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Вознаграждение"
    )
    duration = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)],
        verbose_name="Время на выполнение (в секундах)",
    )
    is_public = models.BooleanField(default=False, verbose_name="Публичная привычка")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        """Мета-класс для настройки отображения модели."""

        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self):
        """
        Строковое представление объекта.

        Returns:
            Строка в формате "email: действие"
        """
        return f"{self.user.email}: {self.action}"

    def clean(self):
        """
        Кастомная валидация модели с бизнес-логикой.

        Выполняет проверки:
        1. Исключить одновременный выбор связанной привычки и указания вознаграждения
        2. У приятной привычки не может быть вознаграждения или связанной привычки
        3. В связанные привычки могут попадать только приятные привычки

        Raises:
            ValidationError: При нарушении бизнес-правил с привязкой к полям
        """
        # Инициализация словаря для сбора ошибок
        errors = {}

        # Подготовка данных для валидаторов, работающих со словарем
        data = {
            "related_habit": self.related_habit,
            "reward": self.reward,
            "is_pleasant": self.is_pleasant,
        }

        # Бизнес-валидаторы, работающие со словарем данных
        business_validators = [
            RelatedHabitRewardValidator(),
            PleasantHabitValidator(),
        ]

        # Применение бизнес-валидаторов
        for validator in business_validators:
            try:
                validator(data)
            except ValidationError as e:
                # Сохранение ошибок с привязкой к полям
                if hasattr(e, "error_dict"):
                    errors.update(e.error_dict)

        # Отдельная валидация связанной привычки (работает с объектом)
        if self.related_habit:
            try:
                RelatedHabitIsPleasantValidator()(self.related_habit)
            except ValidationError as e:
                errors["related_habit"] = str(e.message)

        # Валидация периодичности (добавлено!)
        try:
            PeriodicityValidator()(self.periodicity)
        except ValidationError as e:
            if hasattr(e, "error_dict"):
                errors.update(e.error_dict)

        # Если найдены ошибки - выбрасываем исключение
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """
        Переопределение сохранения с вызовом полной валидации.

        Args:
            *args: Аргументы родительского метода
            **kwargs: Ключевые аргументы родительского метода
        """
        self.full_clean()  # Вызовет clean() и все валидации
        super().save(*args, **kwargs)
