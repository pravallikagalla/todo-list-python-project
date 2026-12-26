"""A beginner-friendly Streamlit to-do list backed by SQLite."""

from datetime import date, datetime
import sqlite3
from pathlib import Path

import streamlit as st


DB_PATH = Path(__file__).with_name("tasks.db")
PRIORITIES = ("High", "Medium", "Low")


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with connect_db() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK (priority IN ('High', 'Medium', 'Low')),
                due_date TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )


def add_task(title, description, priority, due_date):
    with connect_db() as connection:
        connection.execute(
            "INSERT INTO tasks (title, description, priority, due_date) VALUES (?, ?, ?, ?)",
            (title.strip(), description.strip(), priority,
             due_date.isoformat() if due_date else None),
        )


def get_tasks():
    with connect_db() as connection:
        return connection.execute(
            "SELECT * FROM tasks ORDER BY completed ASC, "
            "CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, "
            "due_date IS NULL, due_date ASC, id DESC"
        ).fetchall()


def update_task(task_id, title, description, priority, due_date):
    with connect_db() as connection:
        connection.execute(
            "UPDATE tasks SET title=?, description=?, priority=?, due_date=? WHERE id=?",
            (title.strip(), description.strip(), priority,
             due_date.isoformat() if due_date else None, task_id),
        )


def set_completed(task_id, completed):
    with connect_db() as connection:
        connection.execute("UPDATE tasks SET completed=? WHERE id=?", (int(completed), task_id))


def delete_task(task_id):
    with connect_db() as connection:
        connection.execute("DELETE FROM tasks WHERE id=?", (task_id,))


def display_date(value):
    if not value:
        return "No due date"
    return datetime.strptime(value, "%Y-%m-%d").strftime("%b %d, %Y")


st.set_page_config(page_title="My To-Do List", page_icon="✅", layout="wide")
initialize_database()

st.markdown("""
<style>
    .stApp { background: #f5f7fb; }
    .block-container { max-width: 1050px; padding-top: 2.5rem; }
    h1 { color: #172554; letter-spacing: -1px; }
    .subtitle { color: #64748b; margin-top: -12px; margin-bottom: 28px; }
    [data-testid="stMetric"] { background: white; border: 1px solid #e7eaf1; padding: 16px; border-radius: 14px; }
    [data-testid="stForm"] { background: white; border: 1px solid #e7eaf1; padding: 18px; border-radius: 14px; }
</style>
""", unsafe_allow_html=True)

st.title("✅ My To-Do List")
st.markdown('<p class="subtitle">A calm little space to plan your day and keep moving.</p>', unsafe_allow_html=True)

tasks = get_tasks()
pending = [task for task in tasks if not task["completed"]]
completed = [task for task in tasks if task["completed"]]
metric_cols = st.columns(3)
metric_cols[0].metric("All tasks", len(tasks))
metric_cols[1].metric("Pending", len(pending))
metric_cols[2].metric("Completed", len(completed))

with st.expander("＋  Add a new task", expanded=not tasks):
    with st.form("add_task_form", clear_on_submit=True):
        new_title = st.text_input("Task name *", placeholder="For example: Finish DBMS assignment")
        new_description = st.text_area("Notes (optional)", placeholder="Add a little detail…", height=80)
        left, right = st.columns([1, 1])
        new_priority = left.selectbox("Priority", PRIORITIES, index=1)
        new_due_date = right.date_input("Due date (optional)", value=None)
        submitted = st.form_submit_button("Add task", type="primary", use_container_width=True)
        if submitted:
            if not new_title.strip():
                st.error("Please enter a task name first.")
            else:
                add_task(new_title, new_description, new_priority, new_due_date)
                st.success("Task added.")
                st.rerun()

st.subheader("Your tasks")
filter_choice = st.radio("Show", ("All", "Pending", "Completed"), horizontal=True, label_visibility="collapsed")
shown = [task for task in tasks if filter_choice == "All" or
         (filter_choice == "Pending" and not task["completed"]) or
         (filter_choice == "Completed" and task["completed"])]

if not shown:
    st.info("No tasks here yet. Add one above and it will show up here.")

priority_icon = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}
for task in shown:
    task_id = task["id"]
    with st.container(border=True):
        check_col, content_col, actions_col = st.columns([0.08, 0.68, 0.24], vertical_alignment="center")
        checked = check_col.checkbox("Complete", value=bool(task["completed"]), key=f"done_{task_id}", label_visibility="collapsed")
        if checked != bool(task["completed"]):
            set_completed(task_id, checked)
            st.rerun()
        title_text = f"~~{task['title']}~~" if task["completed"] else f"**{task['title']}**"
        content_col.markdown(title_text)
        details = f"{priority_icon[task['priority']]} {task['priority']} priority  ·  📅 {display_date(task['due_date'])}"
        if task["description"]:
            details += f"  ·  {task['description']}"
        content_col.caption(details)
        with actions_col:
            edit_col, delete_col = st.columns(2)
            with edit_col:
                edit_open = st.button("Edit", key=f"edit_{task_id}", use_container_width=True)
            with delete_col:
                delete_open = st.button("Delete", key=f"delete_{task_id}", use_container_width=True)
        if edit_open:
            st.session_state[f"editing_{task_id}"] = not st.session_state.get(f"editing_{task_id}", False)
        if delete_open:
            delete_task(task_id)
            st.rerun()
        if st.session_state.get(f"editing_{task_id}", False):
            due_value = date.fromisoformat(task["due_date"]) if task["due_date"] else None
            with st.form(f"edit_form_{task_id}"):
                edit_title = st.text_input("Task name", value=task["title"])
                edit_description = st.text_area("Notes", value=task["description"])
                edit_priority = st.selectbox("Priority", PRIORITIES, index=PRIORITIES.index(task["priority"]), key=f"priority_{task_id}")
                edit_due = st.date_input("Due date (optional)", value=due_value, key=f"due_{task_id}")
                save_edit = st.form_submit_button("Save changes", type="primary")
                if save_edit:
                    if not edit_title.strip():
                        st.error("Task name cannot be empty.")
                    else:
                        update_task(task_id, edit_title, edit_description, edit_priority, edit_due)
                        st.session_state[f"editing_{task_id}"] = False
                        st.rerun()

st.divider()
st.caption("Your tasks are stored locally in a SQLite database on this computer.")
