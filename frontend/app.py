from flask import Flask, render_template, request, jsonify, send_file
import requests
import os

app = Flask(__name__)


# ==========================================
# PROJECT PATH
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TEMPLATES_DIR = os.path.join(
    BASE_DIR,
    "templates"
)

LOGO_PATH = os.path.join(
    TEMPLATES_DIR,
    "Srinit_Updated_logo_brown-1.png"
)


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# COLLEGE LOGO
# ==========================================

@app.route("/Srinit_Updated_logo_brown-1.png")
def logo():

    print("Logo path:", LOGO_PATH)
    print("Logo exists:", os.path.exists(LOGO_PATH))

    if not os.path.exists(LOGO_PATH):
        return "Logo file not found", 404

    return send_file(
        LOGO_PATH,
        mimetype="image/png"
    )


# ==========================================
# CHAT API
# ==========================================

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    question = data.get("message", "").strip()

    if not question:
        return jsonify({
            "answer": "Please enter a question.",
            "sources": []
        }), 400

    try:

        # Connect to backend RAG + LLM
        response = requests.post(
            "http://127.0.0.1:5000/api/chat",
            json={
                "question": question
            },
            timeout=120
        )

        # Check backend response
        response.raise_for_status()

        backend_data = response.json()

        # AI answer
        answer = backend_data.get(
            "response",
            "I could not generate an answer."
        )

        # Sources
        sources = backend_data.get(
            "sources",
            []
        )

        return jsonify({
            "answer": answer,
            "sources": sources
        })

    except requests.exceptions.ConnectionError:

        print("ERROR: Backend server is not running.")

        return jsonify({
            "answer": "Unable to connect to the chatbot backend. Please make sure the backend is running on port 5000.",
            "sources": []
        }), 500

    except requests.exceptions.Timeout:

        print("ERROR: Backend request timed out.")

        return jsonify({
            "answer": "The chatbot is taking too long to respond. Please try again.",
            "sources": []
        }), 500

    except requests.exceptions.RequestException as e:

        print("ERROR connecting to backend:", e)

        return jsonify({
            "answer": "There was a problem connecting to the chatbot backend.",
            "sources": []
        }), 500

    except Exception as e:

        print("UNEXPECTED ERROR:", e)

        return jsonify({
            "answer": "An error occurred while processing your question.",
            "sources": []
        }), 500


# ==========================================
# FEEDBACK API
# ==========================================

@app.route("/feedback", methods=["POST"])
def feedback():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "")
    user_feedback = data.get("feedback", "")

    print("----- FEEDBACK -----")
    print("Question:", question)
    print("Feedback:", user_feedback)
    print("--------------------")

    return jsonify({
        "success": True,
        "message": "Feedback received"
    })


# ==========================================
# START FRONTEND SERVER
# ==========================================

if __name__ == "__main__":
    app.run(
        debug=True,
        port=5001
    )
