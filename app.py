"""
app.py - Flask web application for CampusFind.

At startup, the database is auto-seeded if empty, and the custom DSA
structures are rebuilt in memory from SQLite records.
"""

import os
from flask import Flask, flash, redirect, render_template, request, url_for

import db
import seed
from dsa.linked_list import LinkedList


CATEGORIES = [
    "ID Cards",
    "Electronics",
    "Water Bottles",
    "Books",
    "Keys",
    "Bags",
    "Accessories",
]

REPORT_TYPES = ["lost", "found"]


def create_app(db_path=None):
    """Create and configure the Flask application and rebuild DSA structures."""
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret-key")
    active_db_path = db_path or db.get_db_path()

    # Auto-seed SQLite if empty (handles fresh host restarts)
    seed.seed_if_empty(active_db_path)

    # F1: Custom Linked List holding all active lost and found records
    item_list = LinkedList()

    def rebuild_structures():
        """Reload all saved records from SQLite into the custom DSA structures."""
        item_list.clear()
        for record in db.load_all_items(active_db_path):
            item_list.append(record)

    rebuild_structures()

    # Store references on app.config for inspection and tests
    app.config["DB_PATH"] = active_db_path
    app.config["ITEM_LIST"] = item_list

    @app.route("/")
    def index():
        """F1: Display all active item records from the custom linked list."""
        return render_template(
            "index.html",
            items=item_list,
            total_count=len(item_list),
        )

    @app.route("/report", methods=["GET", "POST"])
    def report_item():
        """F1: Add a new lost or found item record to the linked list and SQLite."""
        if request.method == "POST":
            item_name = request.form.get("item_name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            location = request.form.get("location", "").strip()
            date = request.form.get("date", "").strip()
            report_type = request.form.get("report_type", "").strip().lower()

            if not all([item_name, category, description, location, date, report_type]):
                flash("Please fill in all fields before submitting.", "error")
                return render_template(
                    "report.html",
                    categories=CATEGORIES,
                    report_types=REPORT_TYPES,
                    form_data=request.form,
                ), 400

            if report_type not in REPORT_TYPES:
                flash("Report type must be 'lost' or 'found'.", "error")
                return render_template(
                    "report.html",
                    categories=CATEGORIES,
                    report_types=REPORT_TYPES,
                    form_data=request.form,
                ), 400

            new_item = {
                "id": item_list.next_id(),
                "item_name": item_name,
                "category": category,
                "description": description,
                "location": location,
                "date": date,
                "report_type": report_type,
                "status": "open",
            }

            item_list.append(new_item)
            db.insert_item(new_item, active_db_path)
            flash(f"Item {new_item['id']} ({new_item['item_name']}) added.", "success")
            return redirect(url_for("index"))

        return render_template(
            "report.html",
            categories=CATEGORIES,
            report_types=REPORT_TYPES,
            form_data={},
        )

    @app.route("/items/<item_id>")
    def view_item(item_id):
        """F1: View details for a single item found by traversing the linked list."""
        item = item_list.find_by_id(item_id)
        if item is None:
            flash(f"Item {item_id} was not found.", "error")
            return redirect(url_for("index"))
        return render_template("item_detail.html", item=item)

    @app.route("/items/<item_id>/edit", methods=["GET", "POST"])
    def edit_item(item_id):
        """F1: Edit an existing item in the linked list and persist to SQLite."""
        item = item_list.find_by_id(item_id)
        if item is None:
            flash(f"Item {item_id} was not found.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            item_name = request.form.get("item_name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
            location = request.form.get("location", "").strip()
            date = request.form.get("date", "").strip()
            report_type = request.form.get("report_type", "").strip().lower()

            if not all([item_name, category, description, location, date, report_type]):
                flash("Please fill in all required fields.", "error")
                return render_template(
                    "edit_item.html",
                    item=item,
                    categories=CATEGORIES,
                    report_types=REPORT_TYPES,
                ), 400

            updated_fields = {
                "item_name": item_name,
                "category": category,
                "description": description,
                "location": location,
                "date": date,
                "report_type": report_type if report_type in REPORT_TYPES else item["report_type"],
            }

            updated = item_list.update_by_id(item_id, updated_fields)
            db.update_item(updated, active_db_path)
            flash(f"Item {item_id} updated.", "success")
            return redirect(url_for("view_item", item_id=item_id))

        return render_template(
            "edit_item.html",
            item=item,
            categories=CATEGORIES,
            report_types=REPORT_TYPES,
        )

    @app.route("/items/<item_id>/delete", methods=["POST"])
    def delete_item(item_id):
        """F1: Delete an item from the linked list and remove it from SQLite."""
        deleted = item_list.delete_by_id(item_id)
        if deleted is None:
            flash(f"Item {item_id} was not found.", "error")
        else:
            db.delete_item(item_id, active_db_path)
            flash(f"Item {item_id} ({deleted['item_name']}) deleted.", "success")
        return redirect(url_for("index"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
