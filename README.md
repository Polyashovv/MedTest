# MedTest — Task Tracker API

Реализована фича периодических задач для трекера.

## Что добавлено
- CRUD задач (`POST /tasks`, `GET /tasks`, `GET /tasks/{id}`, `PATCH /tasks/{id}`, `DELETE /tasks/{id}`)
- Настройки периодичности в задаче (`recurrence`)
- Генерация экземпляров задач в диапазоне дат (`GET /tasks/occurrences?date_from=...&date_to=...`)

## Поддерживаемые типы периодичности
1. `daily` — каждый `n`-й день
   - поле: `every_n_days` (>=1)
2. `monthly_day` — каждый месяц в конкретный день
   - поле: `day_of_month` (1..30)
3. `specific_dates` — только в перечисленные даты
   - поле: `dates` (список дат)
4. `day_parity` — по четным/нечетным числам месяца
   - поле: `parity`: `even` или `odd`

## Принятые предположения
- `start_date` — дата, начиная с которой задача активна.
- Для `daily` генерация идет с шагом от `start_date`.
- Для `monthly_day` значение ограничено диапазоном 1..30 (как в условии).
- Для `specific_dates` даты до `start_date` игнорируются.
- Эндпоинт `/tasks/occurrences` возвращает «виртуальные» экземпляры задач в заданном диапазоне, без сохранения отдельных записей экземпляров в БД.

## Локальный запуск
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Тесты
```bash
pip install -r requirements-dev.txt
pytest -q
```
