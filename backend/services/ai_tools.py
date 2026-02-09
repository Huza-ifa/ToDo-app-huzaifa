from typing import List, Optional
from sqlmodel import Session, select
from models import Task, User
from uuid import UUID
from datetime import datetime

def add_task(session: Session, user_id: UUID, title: str, description: Optional[str] = None):
    task = Task(user_id=user_id, title=title, description=description)
    session.add(task)
    session.commit()
    session.refresh(task)
    return {"status": "created", "task_id": str(task.id), "title": task.title}

def list_tasks(session: Session, user_id: UUID, completed: Optional[bool] = None):
    statement = select(Task).where(Task.user_id == user_id)
    if completed is not None:
        statement = statement.where(Task.completed == completed)
    tasks = session.exec(statement).all()
    return [{"id": str(t.id), "title": t.title, "completed": t.completed} for t in tasks]

def complete_task(session: Session, user_id: UUID, task_id: str):
    task = session.get(Task, UUID(task_id))
    if not task or task.user_id != user_id:
        return {"error": "Task not found"}
    task.completed = True
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
    return {"status": "completed", "task_id": str(task.id), "title": task.title}

def delete_task(session: Session, user_id: UUID, task_id: str):
    task = session.get(Task, UUID(task_id))
    if not task or task.user_id != user_id:
        return {"error": "Task not found"}
    session.delete(task)
    session.commit()
    return {"status": "deleted", "task_id": task_id}
