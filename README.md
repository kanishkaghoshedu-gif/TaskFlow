# TaskFlow – Personal Task Management App

A simple and organised task management application built with Python, FastAPI, SQLite, HTML, CSS and JavaScript.

## Features

- Create new tasks.
- Edit existing tasks.
- Delete tasks.
- Set task priorities: Low, Medium and High.
- Track task status: Pending, In Progress and Completed.
- Search tasks by title or description.
- Filter tasks by status and priority.
- View task statistics and completion progress.
- REST API documentation through FastAPI.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| SQLite | Database |
| HTML | Webpage structure |
| CSS | Styling |
| JavaScript | Frontend functionality |

## Project Structure

```text
TaskFlow/
├── static/
│   ├── app.js
│   └── style.css
├── templates/
│   └── index.html
├── main.py
├── schema.sql
├── seed_demo.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/kanishkaghoshedu-gif/TaskFlow.git
cd TaskFlow
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn main:app --reload
```

### 6. Open in your browser

http://127.0.0.1:8000

## API Documentation

FastAPI automatically provides interactive API documentation:

http://127.0.0.1:8000/docs

## Database

TaskFlow uses SQLite to store task information. The database schema is defined in `schema.sql`.

## Author

**Kanishka Ghosh**

GitHub: [@kanishkaghoshedu-gif](https://github.com/kanishkaghoshedu-gif)

---

*Built as a Python web development project to practise backend programming, database management and frontend integration.*
