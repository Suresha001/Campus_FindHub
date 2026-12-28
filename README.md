# CampusFind

A simple campus lost-and-found web application built with **Python (Flask)** and **SQLite** and **HTML** and *CSS*, where every core data structure and algorithm is written from scratch in [`dsa/`](dsa/).

- **Live App:** https://campus-findhub.onrender.com
- # Technical Report
- **Tech Stack:** Python, Flask, SQLite, HTML/CSS, pytest, Gunicorn, Render

---

## Features & DSA Logic

| Module | Feature | Custom DSA | How It Works |
| :--- | :--- | :--- | :--- |
| **F1** | Report & manage items | `LinkedList` ([linked_list.py](dsa/linked_list.py)) | Stores active records using `head`/`tail` pointers for add, view, edit, and delete. |
| **F2** | Search & exact lookup | `Linear Search` & `HashTable` ([search.py](dsa/search.py), [hash_table.py](dsa/hash_table.py)) | Linear search scans by name or category; Hash Table does exact lookup by ID or normalized name with separate chaining for collisions. |
| **F3** | Sort & compare | `Bubble Sort` & `Insertion Sort` ([sorting.py](dsa/sorting.py)) | Sorts identical copies of the `LinkedList` by name or date and compares comparisons, steps, and time. |
| **F4** | Match suggestions | Category `HashTable` ([matching.py](dsa/matching.py)) | Indexes open found items by category and filters by similar name, location, or date (within 3 days), showing reasons and a non-proof notice. |
| **F5** | Item claims & review | FIFO `ClaimQueue` ([queue.py](dsa/queue.py)) | Queues claims first-in, first-out; a logged-in reviewer approves or rejects before status becomes `returned`. |
| **F6** | Undo last delete | LIFO `UndoStack` ([stack.py](dsa/stack.py)) | Pushes deleted items onto a stack and restores the latest deletion across the linked list and all hash indexes. |
| **F7** | Performance table | Benchmarks ([performance.py](performance.py)) | Measures real runtime and comparisons on `50`, `100`, and `500` records next to Big-O complexity. |

---

## How Storage & Security Work

- **Persistence Only (`db.py`):** SQLite only stores and reloads rows (`items`, `claims`, `deleted_items`). No `WHERE ... LIKE` or `ORDER BY` queries are used.
- **Startup Rebuild (`app.py`, `seed.py`):** If the database is empty, it auto-seeds **56 synthetic records** (including duplicate names) and rebuilds all custom DSA objects in memory.
- **Privacy:** All records use synthetic aliases (no real names, phone numbers, or IDs). Reviewer pages require `REVIEWER_PASSWORD` and `SECRET_KEY` from environment variables.

---

## Project Structure

```text
Campus_FindHub/
├── app.py                  # Flask routes and reviewer login
├── db.py                   # SQLite load/save helpers
├── seed.py                 # 56 synthetic items + 3 sample claims
├── performance.py          # Benchmarks for 50, 100, and 500 records
├── requirements.txt        # Flask, gunicorn, pytest
├── .env.example            # Example environment variables
├── dsa/                    # Custom data structures and algorithms
├── templates/              # HTML pages
├── static/                 # CSS stylesheet
├── tests/                  # Automated pytest suite (22 tests)
└── docs/                   # Technical report
```

---

## Quick Start (Windows PowerShell)

```powershell
# 1. Clone and enter the folder
git clone https://github.com/Suresha001/Campus_FindHub.git
cd Campus_FindHub

# 2. Create virtual environment and install dependencies
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Set environment variables for reviewer login
$env:SECRET_KEY = "replace-with-a-random-secret"
$env:REVIEWER_PASSWORD = "replace-with-a-strong-password"

# 4. Run the web app
venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Tests & Deployment

- **Run all tests (22 tests):**
  ```powershell
  venv\Scripts\python.exe -m pytest -v
  ```
- **Run CLI benchmarks:**
  ```powershell
  venv\Scripts\python.exe performance.py
  ```
- **Render Start Command:**
  ```text
  gunicorn --workers 1 app:app
  ```
