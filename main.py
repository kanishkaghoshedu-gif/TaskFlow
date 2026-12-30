from pathlib import Path
from contextlib import contextmanager
from datetime import date
from typing import Literal
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
app = FastAPI(title='TaskFlow REST API')
app.mount('/static', StaticFiles(directory=ROOT/'static'), name='static')
@contextmanager
def db():
    conn = sqlite3.connect(ROOT/'tasks.db')
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            conn.executescript((ROOT/'schema.sql').read_text())
            yield conn
    finally:
        conn.close()

Status = Literal['Pending','In Progress','Completed']
class Task(BaseModel):
    title: str = Field(min_length=1,max_length=120,pattern=r'\S')
    description: str = Field(default='',max_length=1000)
    due_date: date | None = None
    priority: Literal['Low','Medium','High'] = 'Medium'
    status: Status = 'Pending'
class StatusUpdate(BaseModel):
    status: Status

@app.get('/',include_in_schema=False)
def home():
    return FileResponse(ROOT/'templates/index.html')

@app.get('/api/tasks')
def tasks(
    status: Status | None = None,
    q: str = '',
    priority: Literal['Low', 'Medium', 'High'] | None = None
):
    sql = 'SELECT * FROM tasks WHERE 1=1'
    args = []

    if status:
        sql += ' AND status=?'
        args.append(status)

    if q:
        sql += ' AND (title LIKE ? OR description LIKE ?)'
        args.extend(['%' + q + '%'] * 2)

    if priority:
        sql += ' AND priority=?'
        args.append(priority)

    with db() as c:
        return [
            dict(r) for r in c.execute(
                sql + " ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, id DESC",
                args
            )
        ]

@app.get('/api/stats')
def stats():
    with db() as c:
        return dict(c.execute("SELECT COUNT(*) total, COUNT(CASE WHEN status='Pending' THEN 1 END) pending, COUNT(CASE WHEN status='In Progress' THEN 1 END) in_progress, COUNT(CASE WHEN status='Completed' THEN 1 END) completed FROM tasks").fetchone())
@app.get('/api/tasks/{task_id}')
def get_task(task_id:int):
    with db() as c:
        row=c.execute('SELECT * FROM tasks WHERE id=?',(task_id,)).fetchone()
        if row is None: raise HTTPException(404,'Task not found')
        return dict(row)
def values(t):
    return (t.title.strip(),t.description,t.due_date.isoformat() if t.due_date else None,t.priority,t.status)
@app.post('/api/tasks',status_code=201)
def create(t:Task):
    with db() as c:
        task_id=c.execute('INSERT INTO tasks(title,description,due_date,priority,status) VALUES(?,?,?,?,?)',values(t)).lastrowid
    return get_task(task_id)
@app.put('/api/tasks/{task_id}')
def update(task_id:int,t:Task):
    with db() as c:
        if not c.execute('UPDATE tasks SET title=?,description=?,due_date=?,priority=?,status=? WHERE id=?',(*values(t),task_id)).rowcount: raise HTTPException(404,'Task not found')
    return get_task(task_id)
@app.patch('/api/tasks/{task_id}/status')
def status(task_id:int,t:StatusUpdate):
    with db() as c:
        if not c.execute('UPDATE tasks SET status=? WHERE id=?',(t.status,task_id)).rowcount: raise HTTPException(404,'Task not found')
    return get_task(task_id)
@app.delete('/api/tasks/{task_id}',status_code=204)
def delete(task_id:int):
    with db() as c:
        if not c.execute('DELETE FROM tasks WHERE id=?',(task_id,)).rowcount: raise HTTPException(404,'Task not found')
    return Response(status_code=204)

