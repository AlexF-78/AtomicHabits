from django.core.exceptions import ValidationError


class RelatedHabitRewardValidator:
    """
    Валидатор: исключить одновременный выбор связанной привычки и указания вознаграждения.

    Правило: нельзя одновременно указывать связанную привычку и вознаграждение.
    Одно из двух должно быть пустым.
    """

    def __call__(self, data):
        """
        Проверка данных привычки.

        Args:
            data (dict): Словарь с данными привычки

        Raises:
            ValidationError: Если нарушено правило связанной привычки/вознаграждения
        """
        related_habit = data.get("related_habit")
        reward = data.get("reward")

        if related_habit and reward:
            raise ValidationError(
                {
                    "related_habit": "Нельзя одновременно указывать связанную привычку и вознаграждение",
                    "reward": "Нельзя одновременно указывать вознаграждение и связанную привычку",
                }
            )


class RelatedHabitIsPleasantValidator:
    """
    Валидатор: в связанные привычки могут попадать только привычки с признаком приятной привычки.

    Правило: если указана связанная привычка, она должна быть помечена как приятная (is_pleasant=True).
    """

    def __call__(self, value):
        """
        Проверка связанной привычки.

        Args:
            value (Habit): Объект связанной привычки или None

        Raises:
            ValidationError: Если связанная привычка не является приятной
        """
        if value and not value.is_pleasant:
            raise ValidationError(
                {"related_habit": "Связанная привычка должна быть приятной привычкой"}
            )


class PleasantHabitValidator:
    """
    Валидатор: у приятной привычки не может быть вознаграждения или связанной привычки.

    Правило: если привычка помечена как приятная (is_pleasant=True),
    то у неё не должно быть ни вознаграждения, ни связанной привычки.
    """

    def __call__(self, data):
        """
        Проверка данных приятной привычки.

        Args:
            data (dict): Словарь с данными привычки

        Raises:
            ValidationError: Если у приятной привычки есть вознаграждение или связанная привычка
        """
        is_pleasant = data.get("is_pleasant")
        reward = data.get("reward")
        related_habit = data.get("related_habit")

        if is_pleasant:
            errors = {}

            if reward:
                errors["reward"] = "У приятной привычки не может быть вознаграждения"

            if related_habit:
                errors["related_habit"] = (
                    "У приятной привычки не может быть связанной привычки"
                )

            if errors:
                raise ValidationError(errors)


class PeriodicityValidator:
    """
    Валидатор: нельзя выполнять привычку реже, чем один раз в неделю (от 1 до 7 дней).

    Правило: периодичность должна быть целым числом от 1 до 7 включительно.
    """

    def __call__(self, value):
        """
        Проверка периодичности привычки.

        Args:
            value: Значение периодичности (int)

        Raises:
            ValidationError: Если периодичность не в диапазоне 1-7 дней
        """
        # Преобразование к целому числу
        try:
            periodicity = int(value)
        except (ValueError, TypeError):
            raise ValidationError(
                {
                    "periodicity": "Периодичность должна быть целым числом (количество дней)"
                }
            )

        # Проверка диапазона
        if periodicity < 1 or periodicity > 7:
            raise ValidationError(
                {
                    "periodicity": "Периодичность должна быть от 1 до 7 дней (не реже одного раза в неделю)"
                }
            )
