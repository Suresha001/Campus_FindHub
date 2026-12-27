"""
app.py - Flask web application for CampusFind.

At startup, the database is auto-seeded if empty, and the custom DSA
structures are rebuilt in memory from SQLite records.
"""

import os
from flask import Flask, flash, redirect, render_template, request, url_for

import db
import seed
from dsa.hash_table import HashTable, normalize_key
from dsa.linked_list import LinkedList
from dsa.matching import (
    find_potential_matches,
    index_found_item,
    unindex_found_item,
)
from dsa.search import (
    hash_lookup_by_id,
    hash_lookup_by_name,
    linear_search,
    normalize_id,
)
from dsa.sorting import compare_sorts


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
    # F2: Custom Hash Tables for exact lookup by ID and normalized name
    id_table = HashTable(capacity=31)
    name_table = HashTable(capacity=31)
    # F4: Custom Hash Table indexing open found items by category
    found_category_table = HashTable(capacity=31)

    def index_item(item):
        """Insert a single item into all hash table indexes."""
        id_table.put(normalize_id(item["id"]), item)
        name_table.add_item(normalize_key(item["item_name"]), item)
        index_found_item(found_category_table, item)

    def unindex_item(item_id, item_name, category_name):
        """Remove a single item from all hash table indexes."""
        id_table.delete(normalize_id(item_id))
        name_table.remove_item(normalize_key(item_name), item_id)
        unindex_found_item(found_category_table, category_name, item_id)

    def rebuild_structures():
        """Reload all saved records from SQLite into the custom DSA structures."""
        item_list.clear()
        id_table.clear()
        name_table.clear()
        found_category_table.clear()
        for record in db.load_all_items(active_db_path):
            item_list.append(record)
            index_item(record)

    rebuild_structures()

    # Store references on app.config for inspection and tests
    app.config["DB_PATH"] = active_db_path
    app.config["ITEM_LIST"] = item_list
    app.config["ID_TABLE"] = id_table
    app.config["NAME_TABLE"] = name_table
    app.config["FOUND_CATEGORY_TABLE"] = found_category_table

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
            index_item(new_item)
            db.insert_item(new_item, active_db_path)

            if new_item["report_type"] == "lost":
                flash(
                    f"Lost item {new_item['id']} ({new_item['item_name']}) added. Checking potential matches.",
                    "success",
                )
                return redirect(url_for("match_suggestions", item_id=new_item["id"]))

            flash(f"Found item {new_item['id']} ({new_item['item_name']}) added.", "success")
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

            old_name = item["item_name"]
            old_category = item["category"]
            updated = item_list.update_by_id(item_id, updated_fields)
            # Update name and category hash indexes when item fields change
            if normalize_key(old_name) != normalize_key(updated["item_name"]):
                name_table.remove_item(normalize_key(old_name), item_id)
                name_table.add_item(normalize_key(updated["item_name"]), updated)
            unindex_found_item(found_category_table, old_category, item_id)
            index_found_item(found_category_table, updated)
            id_table.put(normalize_id(item_id), updated)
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
            unindex_item(item_id, deleted["item_name"], deleted["category"])
            db.delete_item(item_id, active_db_path)
            flash(f"Item {item_id} ({deleted['item_name']}) deleted.", "success")
        return redirect(url_for("index"))

    @app.route("/search")
    def search_items():
        """F2: Linear search (name/category) and Hash Table exact lookup (ID/name)."""
        mode = request.args.get("mode", "")

        linear_query = request.args.get("query", "").strip()
        search_by = request.args.get("search_by", "name")
        linear_results = None
        linear_comparisons = 0

        hash_query = request.args.get("hash_query", "").strip()
        lookup_by = request.args.get("lookup_by", "id")
        hash_results = None
        hash_comparisons = 0
        hash_bucket = -1

        if mode == "linear" and linear_query:
            linear_results, linear_comparisons = linear_search(
                item_list, linear_query, search_by=search_by
            )
        elif mode == "hash" and hash_query:
            if lookup_by == "name":
                hash_results, hash_comparisons, hash_bucket = hash_lookup_by_name(
                    name_table, hash_query
                )
            else:
                found_item, hash_comparisons, hash_bucket = hash_lookup_by_id(
                    id_table, hash_query
                )
                hash_results = LinkedList()
                if found_item is not None:
                    hash_results.append(found_item)

        return render_template(
            "search.html",
            mode=mode,
            linear_query=linear_query,
            search_by=search_by,
            linear_results=linear_results,
            linear_comparisons=linear_comparisons,
            hash_query=hash_query,
            lookup_by=lookup_by,
            hash_results=hash_results,
            hash_comparisons=hash_comparisons,
            hash_bucket=hash_bucket,
            id_stats={"size": id_table.size, "capacity": id_table.capacity, "collisions": id_table.collisions},
            name_stats={"size": name_table.size, "capacity": name_table.capacity, "collisions": name_table.collisions},
        )

    @app.route("/sort")
    def sort_items():
        """F3: Run Bubble Sort and Insertion Sort on the same input and compare."""
        sort_by = request.args.get("sort_by", "name")
        if sort_by not in ("name", "date"):
            sort_by = "name"

        order = request.args.get("order", "asc")
        if order not in ("asc", "desc"):
            order = "asc"

        descending = order == "desc"
        bubble_res, insertion_res, outputs_match = compare_sorts(
            item_list, sort_by=sort_by, descending=descending
        )

        return render_template(
            "sort.html",
            sort_by=sort_by,
            order=order,
            bubble_res=bubble_res,
            insertion_res=insertion_res,
            outputs_match=outputs_match,
            sorted_items=insertion_res.sorted_list,
            total_count=len(item_list),
        )

    @app.route("/matches")
    def match_suggestions():
        """F4: Suggest found items for a lost item using the category HashTable."""
        lost_items = LinkedList()
        for record in item_list:
            if record["report_type"] == "lost":
                lost_items.append(record)

        selected_id = request.args.get("item_id", "").strip()
        selected_lost = None
        suggestions = None
        candidates_checked = 0

        if selected_id:
            candidate_lost = item_list.find_by_id(selected_id)
            if candidate_lost is not None and candidate_lost["report_type"] == "lost":
                selected_lost = candidate_lost
                suggestions, candidates_checked = find_potential_matches(
                    selected_lost, found_category_table
                )
            else:
                flash(f"Lost item {selected_id} was not found.", "error")

        return render_template(
            "matches.html",
            lost_items=lost_items,
            selected_id=selected_id,
            selected_lost=selected_lost,
            suggestions=suggestions,
            candidates_checked=candidates_checked,
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
