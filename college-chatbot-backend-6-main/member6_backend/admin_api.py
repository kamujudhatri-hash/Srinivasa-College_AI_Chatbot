import json
import os
from flask import Blueprint, jsonify, request

admin_api = Blueprint("admin_api", __name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "college_data.json")


def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def get_current_college_data():
    return load_data()


@admin_api.route("/api/admin/update", methods=["POST"])
def update_data():
    data = request.get_json()

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body is required"}), 400

    current_data = load_data()
    current_data.update(data)
    save_data(current_data)

    return jsonify({
        "message": "College information updated successfully",
        "data": current_data
    }), 200


@admin_api.route("/api/admin/data", methods=["GET"])
def get_data():
    return jsonify({
        "data": load_data()
    }), 200