import requests
from .prompts import build_prompt_payload

LM_STUDIO_URL = "http://localhost:1234/v1/chat/completions"
MODEL_NAME = "llama-3.2-3b-instruct"


def generate_final_response(
    question: str,
    context_chunks: list,
    intent: str
) -> str:

    if intent == "out_of_domain":
        return "I can only assist with college-related queries, academics, and campus information."

    if not context_chunks:
        return "I don't have enough information in the provided college documents to answer this question."

    context_texts = []

    for chunk in context_chunks:
        if isinstance(chunk, dict):
            context_texts.append(chunk.get("text", ""))
        else:
            context_texts.append(str(chunk))

    messages = build_prompt_payload(
        question,
        context_texts
    )

    try:
        response = requests.post(
            LM_STUDIO_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "temperature": 0,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data["choices"][0]["message"]["content"].strip()

    except Exception as e:
        print("LM Studio Error:", e)
        return "Sorry, I was unable to generate a response right now."