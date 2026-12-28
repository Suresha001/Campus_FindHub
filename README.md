# CampusFind

A simple campus lost-and-found web application built with **Python**, **Flask**, **SQLite**, and **HTML/CSS**, where every core data structure and algorithm is implemented from scratch inside [`dsa/`](dsa/).

- **Live App:** https://campus-findhub.onrender.com
- **Technical Report:** [CampusFind_Technical_Report/CampusFind_Technical_Report.pdf](CampusFind_Technical_Report/CampusFind_Technical_Report.pdf)
- **Tech Stack:** Python, Flask, SQLite, HTML/CSS, pytest, Gunicorn, Render
To sign_in to reviewer page needs reviewer  password and edits or deletes happens after sign_in
---

## Website Pages & How They Connect to F1–F7

Every navigation tab on the live website maps directly to one of the seven required DSA modules:

| Website Page / Action | Module | Custom DSA | What Happens on This Page |
| :--- | :--- | :--- | :--- |
| **Browse Items** (`/`) & **+ Report Item** (`/report`) | **F1** | `LinkedList` ([linked_list.py](dsa/linked_list.py)) | Displays all active lost/found records, adds new reports, and (when signed in as a reviewer) edits or deletes listings using head/tail pointer operations. |
| **Search & Lookup** (`/search`) | **F2** | `Linear Search` & `HashTable` ([search.py](dsa/search.py), [hash_table.py](dsa/hash_table.py)) | Scans items by keyword/category via Linear Search, or jumps directly to an exact Item ID or normalized name in `O(1)` average time via Hash Table with separate chaining. |
| **Sort Listings** (`/sort`) | **F3** | `Bubble Sort` & `Insertion Sort` ([sorting.py](dsa/sorting.py)) | Sorts identical copies of the active `LinkedList` by name or date and displays step/comparison counts and runtime inside the technical details panel. |
| **Smart Matches** (`/matches`) | **F4** | Category `HashTable` ([matching.py](dsa/matching.py)) | Indexes open found items by category and filters candidates by similar name, location, or date (±3 days) with clear match reasons and a non-proof notice. |
| **Claims & Verification** (`/claims`) & **Reviewer Queue** (`/reviewer`) | **F5** | FIFO `ClaimQueue` ([queue.py](dsa/queue.py)) | Public users submit ownership claims into a first-in, first-out queue; an authenticated reviewer signs in to approve or reject claims in order before marking an item `Returned`. |
| **Undo Last Delete** (`/undo`, Reviewer-only) | **F6** | LIFO `UndoStack` ([stack.py](dsa/stack.py)) | Restores the most recently deleted item back into the `LinkedList`, all `HashTable` indexes, and SQLite. |
| **System Benchmarks** (`/performance`) | **F7** | Benchmarks ([performance.py](performance.py)) | Runs live runtime and comparison benchmarks across 50, 100, and 500 records alongside theoretical Big-O complexity. |

### End-to-End User Flow
1. **Report or Browse (`F1`):** A student reports a lost or found item on `/report` or browses active listings on `/`.
2. **Search or Sort (`F2` & `F3`):** Visitors search by keyword/category or exact ID/name on `/search`, or sort listings by name/date on `/sort`.
3. **Check Potential Matches (`F4`):** When a lost item is reported or selected on `/matches`, CampusFind suggests matching found items from the same category with reasons (reminding users that a match is not proof of ownership).
4. **Claim & Verify (`F5`):** A user clicks **Claim this item** to send a claim into the FIFO queue on `/claims`; a reviewer signs in on `/reviewer` to approve or reject claims in order.
5. **Undo Mistakes (`F6`) & Inspect Benchmarks (`F7`):** Signed-in reviewers can undo accidental deletions on `/`, and anyone can run live 50/100/500 benchmarks on `/performance`.

---

## How Storage, Access Control & Startup Work

- **SQLite Persistence Only (`db.py`):** SQLite is used strictly for saving and loading rows (`items`, `claims`, `deleted_items`) — no SQL `WHERE ... LIKE` or `ORDER BY` shortcuts are used.
- **Startup Auto-Seed & Rebuild (`app.py`, `seed.py`):** When the app starts and the database is empty, it automatically seeds **56 synthetic items** (including duplicate names) and **3 sample claims**, then rebuilds all in-memory DSA structures from SQLite.
- **Access Control & Privacy:** Public users can browse, search, sort, check matches, report items, and submit claims (using synthetic aliases with no real personal data). Editing, deleting, undoing deletions, and approving/rejecting claims require reviewer sign-in using `REVIEWER_PASSWORD` and `SECRET_KEY` environment variables.

---

## Project Structure

```text
Campus_FindHub/
├── app.py                        # Flask routes, startup rebuild, reviewer auth
├── db.py                         # SQLite load/save helpers
├── seed.py                       # 56 synthetic items + 3 sample claims
├── performance.py                # Benchmarks for 50, 100, and 500 records
├── requirements.txt              # Flask, gunicorn, pytest
├── .env.example                  # Example environment variables
├── dsa/                          # Custom data structures and algorithms (F1–F6)
├── templates/                    # HTML pages
├── static/                       # CSS stylesheet (style.css)
├── tests/                        # Automated pytest suite (22 tests)
├── CampusFind_Technical_Report/  # Technical report (PDF / Word / Markdown)
└── Screenshots/                  # Captured screenshots of the live site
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

# 3. Set environment variables for reviewer sign-in
$env:SECRET_KEY = "replace-with-a-random-secret"
$env:REVIEWER_PASSWORD = "replace-with-a-strong-password"

# 4. Run the web app locally
venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Tests & Deployment

- **Run the test suite (22 tests):**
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
