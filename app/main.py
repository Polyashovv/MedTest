from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from .db import Base, engine, get_db
from .models import Task
from .schemas import TaskCreate, TaskOut, TaskUpdate, RecurrenceConfig, TaskOccurrence
from .recurrence import generate_dates

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medical Task Tracker")


@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = Task(
        title=payload.title,
        description=payload.description,
        start_date=payload.start_date,
        recurrence=payload.recurrence.model_dump(mode="json"),
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(Task).order_by(Task.id).all()


@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    updates = payload.model_dump(exclude_unset=True)
    if "recurrence" in updates:
        updates["recurrence"] = payload.recurrence.model_dump(mode="json")

    for key, value in updates.items():
        setattr(task, key, value)

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


@app.get("/tasks/occurrences", response_model=list[TaskOccurrence])
def list_occurrences(
    date_from: date = Query(...),
    date_to: date = Query(...),
    db: Session = Depends(get_db),
):
    if date_to < date_from:
        raise HTTPException(status_code=400, detail="date_to must be >= date_from")

    tasks = db.query(Task).all()
    occurrences: list[TaskOccurrence] = []
    for task in tasks:
        recurrence = RecurrenceConfig.model_validate(task.recurrence)
        for occ_date in generate_dates(date_from, date_to, recurrence, task.start_date):
            occurrences.append(
                TaskOccurrence(
                    task_id=task.id,
                    date=occ_date,
                    title=task.title,
                    description=task.description,
                )
            )

    occurrences.sort(key=lambda item: (item.date, item.task_id))
    return occurrences
