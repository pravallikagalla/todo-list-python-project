# To-Do List Application

A simple task manager made with Python, Streamlit, and SQLite. Add tasks, edit or delete them, mark them complete, choose a priority, and set an optional due date. Tasks are saved on your computer in SQLite.

## What you need

- Python 3.9 or newer
- Git
- Visual Studio Code (optional, for editing)

## Run it on macOS

1. Open this project folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create a private Python environment: `python3 -m venv .venv`
4. Turn it on: `source .venv/bin/activate`
5. Install the app package: `python -m pip install -r requirements.txt`
6. Start the app: `streamlit run app.py`
7. Streamlit will show a local address, usually `http://localhost:8501`. Open it in your browser.

To stop the app, click the terminal and press **Control+C**. Next time, open a terminal in this folder, run `source .venv/bin/activate`, then `streamlit run app.py`.

## How the project is organized

- `app.py` contains the page, task forms, and SQLite operations.
- `requirements.txt` lists the Python package needed by the app.
- `.gitignore` keeps local environment files and the private task database out of Git.
- `tasks.db` is created automatically the first time the app runs. It stays on this computer.

## Publish to GitHub

After installing Git and signing in to GitHub, create an empty repository named `todo-list-python-project` on GitHub (do not add a README there). Then, in this folder's terminal, run:

```bash
git init
git add app.py README.md requirements.txt .gitignore
git commit -m "Build Streamlit to-do list app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/todo-list-python-project.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. GitHub may ask you to sign in through a browser. Never put your password or access token in the remote URL.

## VS Code extensions

The recommended extensions are **Python** and **Pylance** by Microsoft. Search for those names in VS Code's Extensions view and select Install. Select `.venv/bin/python` as the interpreter after creating the environment.
