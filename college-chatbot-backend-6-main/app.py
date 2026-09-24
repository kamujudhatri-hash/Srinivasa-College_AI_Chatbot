from flask import Flask, request, jsonify
from flask_cors import CORS

from intent_classification.intent_classifier import classify_intent
from admin_api import admin_api

from member6_backend.member2_rag.retrieval import retrieve_documents
from member6_backend.member1_llm.response_generator import generate_final_response


app = Flask(__name__)
CORS(app)

app.register_blueprint(admin_api)


@app.route("/")
def home():
    return jsonify({
        "message": "College Chatbot Backend API is running"
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body is required"
        }), 400

    question = data.get("question", "").strip()

    if not question:
        return jsonify({
            "error": "Question is required"
        }), 400

    # Step 1: Intent Classification
    intent = classify_intent(question)

    # Step 2: Handle out-of-domain questions
    if intent == "OUT_OF_DOMAIN":
        response = generate_final_response(
            question,
            [],
            "out_of_domain"
        )

        return jsonify({
            "question": question,
            "intent": intent,
            "response": response,
            "sources": []
        })

    # Step 3: Retrieve relevant documents using FAISS
    retrieved_documents = retrieve_documents(
        question,
        top_k=3
    )

    # Step 4: Extract only text for LLM context
    context_chunks = [
        document["text"]
        for document in retrieved_documents
    ]

    # Step 5: Generate final answer using local LLM
    response = generate_final_response(
        question,
        context_chunks,
        intent
    )

    # Step 6: Prepare source information
    sources = [
        {
            "source": document["source"],
            "page": document["page"],
            "score": document["score"]
        }
        for document in retrieved_documents
    ]

    return jsonify({
        "question": question,
        "intent": intent,
        "response": response,
        "sources": sources
    })


if __name__ == "__main__":
    app.run(debug=True)