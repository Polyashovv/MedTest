from datetime import date, timedelta

from .schemas import RecurrenceConfig, RecurrenceType, DayParity


def date_matches(start_date: date, candidate: date, recurrence: RecurrenceConfig) -> bool:
    if candidate < start_date:
        return False

    if recurrence.type == RecurrenceType.DAILY:
        delta_days = (candidate - start_date).days
        return delta_days % recurrence.every_n_days == 0

    if recurrence.type == RecurrenceType.MONTHLY_DAY:
        return candidate.day == recurrence.day_of_month

    if recurrence.type == RecurrenceType.SPECIFIC_DATES:
        return candidate in recurrence.dates

    if recurrence.type == RecurrenceType.DAY_PARITY:
        if recurrence.parity == DayParity.EVEN:
            return candidate.day % 2 == 0
        return candidate.day % 2 == 1

    return False


def generate_dates(start_date: date, end_date: date, recurrence: RecurrenceConfig, task_start_date: date):
    current = start_date
    while current <= end_date:
        if date_matches(task_start_date, current, recurrence):
            yield current
        current += timedelta(days=1)
