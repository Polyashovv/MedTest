from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, model_validator


class RecurrenceType(str, Enum):
    DAILY = "daily"
    MONTHLY_DAY = "monthly_day"
    SPECIFIC_DATES = "specific_dates"
    DAY_PARITY = "day_parity"


class DayParity(str, Enum):
    EVEN = "even"
    ODD = "odd"


class RecurrenceConfig(BaseModel):
    type: RecurrenceType
    every_n_days: int | None = Field(default=None, ge=1)
    day_of_month: int | None = Field(default=None, ge=1, le=30)
    dates: list[date] | None = None
    parity: DayParity | None = None

    @model_validator(mode="after")
    def validate_by_type(self):
        if self.type == RecurrenceType.DAILY:
            if self.every_n_days is None:
                raise ValueError("every_n_days is required for daily recurrence")
        elif self.type == RecurrenceType.MONTHLY_DAY:
            if self.day_of_month is None:
                raise ValueError("day_of_month is required for monthly_day recurrence")
        elif self.type == RecurrenceType.SPECIFIC_DATES:
            if not self.dates:
                raise ValueError("dates must contain at least one date")
        elif self.type == RecurrenceType.DAY_PARITY:
            if self.parity is None:
                raise ValueError("parity is required for day_parity recurrence")
        return self


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=1024)
    start_date: date
    recurrence: RecurrenceConfig


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1024)
    start_date: date | None = None
    recurrence: RecurrenceConfig | None = None


class TaskOut(TaskBase):
    id: int

    class Config:
        from_attributes = True


class TaskOccurrence(BaseModel):
    task_id: int
    date: date
    title: str
    description: str
