# flask-expense-tracker

A full-stack **Expense Tracker** web application built with **Python (Flask)**, **SQLite (SQLAlchemy)**, **Tailwind CSS**, and **Chart.js**.

## Features

- **Add, Edit & Delete Expenses**: Full CRUD support backed by SQLite.
- **Dashboard Summary**: Live total expenses, transaction count, and top spending category.
- **Interactive Charts**: Category breakdown (Doughnut chart) and daily spending trend (Bar chart) powered by Chart.js.
- **Date & Category Filters**: Filter expenses by date range and category.
- **CSV Export**: Download filtered expenses as `expenses.csv`.

## Project Structure

```text
flask-expense-tracker/
├── app.py                  # Flask routes & SQLAlchemy SQLite model
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore rules
├── README.md               # Documentation
└── templates/
    ├── base.html           # Layout with Tailwind CSS & Chart.js CDNs
    ├── index.html          # Main dashboard, charts, filters & table
    └── edit.html           # Edit expense form
```

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/flask-expense-tracker.git
cd flask-expense-tracker
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the App

```bash
python app.py
```

Open your browser and go to `http://127.0.0.1:5000`.
