from django.db import migrations, models


def convert_periodicity_values(apps, schema_editor):
    """Конвертирует значения periodicity из строк в числа"""
    Habit = apps.get_model("habits", "Habit")

    for habit in Habit.objects.all():
        # Получаем текущее значение (в старой базе это строка)
        old_value = habit.periodicity

        # Конвертируем
        if old_value == "daily":
            habit.periodicity = 1
        elif old_value == "weekly":
            habit.periodicity = 7
        elif isinstance(old_value, str) and old_value.isdigit():
            # Если уже число в строке
            value = int(old_value)
            habit.periodicity = 1 if value < 1 or value > 7 else value
        else:
            # По умолчанию
            habit.periodicity = 1

        habit.save(update_fields=["periodicity"])


def reverse_conversion(apps, schema_editor):
    """Обратная конвертация (для отката миграции)"""
    Habit = apps.get_model("habits", "Habit")

    for habit in Habit.objects.all():
        # Конвертируем обратно в строки
        if habit.periodicity == 1:
            habit.periodicity = "daily"
        elif habit.periodicity == 7:
            habit.periodicity = "weekly"
        else:
            habit.periodicity = str(habit.periodicity)

        habit.save(update_fields=["periodicity"])


class Migration(migrations.Migration):
    dependencies = [
        ("habits", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(convert_periodicity_values, reverse_conversion),
        migrations.AlterField(
            model_name="habit",
            name="periodicity",
            field=models.PositiveIntegerField(
                default=1,
                help_text="Через сколько дней повторять привычку (от 1 до 7)",
                verbose_name="Периодичность (в днях)",
            ),
        ),
    ]
