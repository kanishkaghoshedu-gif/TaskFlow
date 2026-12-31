
from pathlib import Path
from contextlib import contextmanager
from datetime import date
from typing import Literal
import os

import psycopg
from psycopg.rows import dict_row

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


ROOT = Path(__file__).parent

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="TaskFlow REST API")

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)


# PostgreSQL database connection
@contextmanager
def db():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    with psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    ) as conn:
        yield conn


Status = Literal["Pending", "In Progress", "Completed"]


class Task(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=120,
        pattern=r"\S"
    )
    description: str = Field(default="", max_length=1000)
    due_date: date | None = None
    priority: Literal["Low", "Medium", "High"] = "Medium"
    status: Status = "Pending"


class StatusUpdate(BaseModel):
    status: Status


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "templates" / "index.html")


# Get tasks with optional filters
@app.get("/api/tasks")
def tasks(
    status: Status | None = None,
    q: str = "",
    priority: Literal["Low", "Medium", "High"] | None = None
):
    sql = "SELECT * FROM tasks WHERE 1=1"
    args = []

    if status:
        sql += " AND status = %s"
        args.append(status)

    if q:
        sql += " AND (title ILIKE %s OR description ILIKE %s)"
        args.extend(["%" + q + "%"] * 2)

    if priority:
        sql += " AND priority = %s"
        args.append(priority)

    sql += """
        ORDER BY
        CASE priority
            WHEN 'High' THEN 1
            WHEN 'Medium' THEN 2
            ELSE 3
        END,
        id DESC
    """

    with db() as c:
        rows = c.execute(sql, args).fetchall()
        return rows


# Dashboard statistics
@app.get("/api/stats")
def stats():
    sql = """
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (
                WHERE status = 'Pending'
            ) AS pending,
            COUNT(*) FILTER (
                WHERE status = 'In Progress'
            ) AS in_progress,
            COUNT(*) FILTER (
                WHERE status = 'Completed'
            ) AS completed
        FROM tasks
    """

    with db() as c:
        return c.execute(sql).fetchone()


# Get one task
@app.get("/api/tasks/{task_id}")
def get_task(task_id: int):
    with db() as c:
        row = c.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(404, "Task not found")

        return row


# Prepare task values
def values(t):
    return (
        t.title.strip(),
        t.description,
        t.due_date,
        t.priority,
        t.status
    )


# Create task
@app.post("/api/tasks", status_code=201)
def create(t: Task):
    with db() as c:
        row = c.execute(
            """
            INSERT INTO tasks
            (title, description, due_date, priority, status)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            values(t)
        ).fetchone()

        task_id = row["id"]

    return get_task(task_id)


# Update complete task
@app.put("/api/tasks/{task_id}")
def update(task_id: int, t: Task):
    with db() as c:
        result = c.execute(
            """
            UPDATE tasks
            SET title = %s,
                description = %s,
                due_date = %s,
                priority = %s,
                status = %s
            WHERE id = %s
            """,
            (*values(t), task_id)
        )

        if result.rowcount == 0:
            raise HTTPException(404, "Task not found")

    return get_task(task_id)


# Update task status
@app.patch("/api/tasks/{task_id}/status")
def status(task_id: int, t: StatusUpdate):
    with db() as c:
        result = c.execute(
            """
            UPDATE tasks
            SET status = %s
            WHERE id = %s
            """,
            (t.status, task_id)
        )

        if result.rowcount == 0:
            raise HTTPException(404, "Task not found")

    return get_task(task_id)


# Delete task
@app.delete("/api/tasks/{task_id}", status_code=204)
def delete(task_id: int):
    with db() as c:
        result = c.execute(
            "DELETE FROM tasks WHERE id = %s",
            (task_id,)
        )

        if result.rowcount == 0:
            raise HTTPException(404, "Task not found")

    return Response(status_code=204)
