from flask import Flask, request, jsonify
from flask_cors import CORS

# =====================================
# Member 4: Intent Classification
# =====================================
from intent_classification.intent_classifier import classify_intent
from intent_classification.response_handler import get_response

# =====================================
# Member 2: RAG Retrieval
# =====================================
from member6_backend.member2_rag.retrieval import retrieve_documents

# =====================================
# Member 1: LLM Response Generator
# =====================================
from member6_backend.member1_llm.response_generator import generate_final_response

# =====================================
# Member 6: Admin API
# =====================================
from admin_api import admin_api


# =====================================
# Flask App
# =====================================
app = Flask(__name__)

CORS(app)


# =====================================
# Register Admin API
# =====================================
app.register_blueprint(admin_api)


# =====================================
# Home API
# =====================================
@app.route("/")
def home():
    return jsonify({
        "message": "College Chatbot Backend API is running"
    })


# =====================================
# Chat API
# =====================================
@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "JSON data is required"
        }), 400

    question = data.get("question", "").strip()

    if not question:
        return jsonify({
            "error": "Question is required"
        }), 400


    # =====================================
    # Member 4: Intent Classification
    # =====================================
    intent = classify_intent(question)


    # =====================================
    # Member 4: Response Handling
    # =====================================
    response = get_response(intent)


    # =====================================
    # Member 2: RAG Retrieval
    # =====================================
    documents = retrieve_documents(question)


    # =====================================
    # Convert RAG documents into context
    # =====================================
    context_chunks = [
        f"Source: {doc.get('source', 'Unknown')}\n"
        f"Page: {doc.get('page', 'N/A')}\n"
        f"{doc.get('text', '')}"
        for doc in documents
    ]


    # =====================================
    # Convert intent for LLM
    # =====================================
    llm_intent = (
        "out_of_domain"
        if intent == "OUT_OF_DOMAIN"
        else "in_domain"
    )


    # =====================================
    # Member 1: Generate Final Response
    # =====================================
    final_response = generate_final_response(
        query=question,
        context_chunks=context_chunks,
        intent=llm_intent
    )


    # =====================================
    # Return Final Response
    # =====================================
    return jsonify({
        "question": question,
        "intent": intent,
        "response": final_response,
        "documents": documents
    })


# =====================================
# Run Flask Server
# =====================================
if __name__ == "__main__":
    app.run(debug=True)

