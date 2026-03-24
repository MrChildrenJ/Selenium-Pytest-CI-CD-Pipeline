"""
TodoMVC-compatible REST API built with FastAPI.
Mirrors the todo-backend spec: https://www.todobackend.com/
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid

app = FastAPI(title="TodoMVC API", version="1.0.0")

# In-memory store: {id: todo_dict}
_todos: dict[str, dict] = {}


class TodoCreate(BaseModel):
    title: str
    completed: bool = False
    order: Optional[int] = None


class TodoPatch(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None
    order: Optional[int] = None


def _to_response(todo: dict, base_url: str = "http://localhost:8000") -> dict:
    return {**todo, "url": f"{base_url}/todos/{todo['id']}"}


@app.get("/todos")
def list_todos():
    return list(_todos.values())


@app.post("/todos", status_code=201)
def create_todo(body: TodoCreate):
    todo_id = str(uuid.uuid4())
    todo = {
        "id": todo_id,
        "title": body.title,
        "completed": body.completed,
        "order": body.order,
        "url": f"http://localhost:8000/todos/{todo_id}",
    }
    _todos[todo_id] = todo
    return todo


@app.get("/todos/{todo_id}")
def get_todo(todo_id: str):
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    return _todos[todo_id]


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: str, body: TodoPatch):
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo = _todos[todo_id]
    if body.title is not None:
        todo["title"] = body.title
    if body.completed is not None:
        todo["completed"] = body.completed
    if body.order is not None:
        todo["order"] = body.order
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: str):
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    del _todos[todo_id]


@app.delete("/todos", status_code=204)
def delete_all_todos():
    _todos.clear()
