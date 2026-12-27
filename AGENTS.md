# CampusFind: Rules for the agent

## Source of truth
- Read the `CampusFind-DSA-CourseProject (1).pdf` and AGENTS.md in this folder before doing anything.
- Follow all technical, functional, and submission requirements from the PDF, except for the authorship rule overridden below.
- Do not add features the PDF does not ask for. If something is unclear, ask me.
- Deadline: 28-12-2026. Get a working, deployed app first, then polish.

## Who writes what
- Override the PDF's authorship rule: **you (the agent) must write every file in the project**, including all core DSA implementations inside `dsa/`.
- Write clean, beginner-friendly logic for every file in `dsa/`, with short comments explaining every step so I can easily read and explain the code during evaluation.
- Write the Flask app, SQLite database code, HTML/CSS/JS, synthetic seed data, unit tests, deployment files, and documentation drafts.

## Stack
Python, Flask, HTML, CSS, JavaScript, SQLite, pytest, gunicorn, Git, GitHub, Render.

## Folder structure
    app.py                 routes
    db.py                  SQLite load and save
    seed.py                synthetic data
    performance.py         timing and comparison counts
    dsa/linked_list.py  dsa/hash_table.py  dsa/queue.py  dsa/stack.py
    dsa/search.py  dsa/sorting.py  dsa/matching.py
    templates/  static/  tests/  docs/
    requirements.txt  README.md  .gitignore  .env.example

## DSA restrictions
- No dict, set, deque, sorted(), .sort(), heapq or bisect in place of the assessed logic.
- A plain Python list may be used only as the bucket array of the hash table (and for temporary benchmark test inputs).
- Database queries must not do the searching, sorting or matching (no WHERE name LIKE, no ORDER BY). SQLite only stores and reloads records.
- The Flask app must actually call the custom DSA classes in `dsa/`. Rebuild them from SQLite at startup.

## Required features
- F1 (linked list): add, view, edit, delete. Fields: ID, item name, category, description, location, date, report type (lost/found), status.
- F2: linear search by name or category. Hash table exact lookup by ID or normalized name, with collision handling and missing-key handling.
- F3: bubble sort AND insertion sort, by name or date, compared on the same input.
- F4: hash table indexing found items by category. When a lost item is reported, filter candidates by similar name, location or date. Show the reason for each suggestion and state that it is not proof of ownership.
- F5 (queue): claims on found items, processed first in, first out. A reviewer approves or rejects. An item becomes "returned" only after reviewer approval.
- F6 (stack): undo the latest delete (last in, first out) and update all indexes.
- F7: table of execution time, comparisons where relevant, input size (50, 100, 500), next to theoretical time and space complexity. Use real measurements only.

## Security and privacy
- Claim verification is private: reviewer pages need a login.
- Reviewer password and secret key come from environment variables. Never commit them.
- Synthetic data only. No real names, phone numbers or IDs.

## Data and tests
- At least 50 records, including duplicate names.
- Tests must cover: unsuccessful search, no match, empty queue, empty stack, multiple claims on one item, undo after delete, hash collisions.
- Seed the database automatically if it is empty (the host may reset the SQLite file).

## Deliverables
- README: setup, features, DSA logic, live URL.
- docs/report.md: problem, design, data structures, algorithms, complexity, tests (input, expected, actual, runtime, complexity), screenshots, limitations, methodology.
- GitHub repository with meaningful commits, and a public live URL.

## How to work
1. First show me a plan and wait for my approval.
2. Work one module at a time. After each: run it, run tests, tell me how to check it in the browser, then suggest a commit message. Wait for me before the next one.
3. Ask before installing anything, deleting files or pushing to GitHub.
4. Never invent test results, timings, don't over-engineer anything, screenshots or a live URL.
5. Keep code simple and beginner-level, with short comments so it is easy to explain anytime.
