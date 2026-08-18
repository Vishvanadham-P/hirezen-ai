# backend/app.py
import os
import time
import re
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai
from functools import wraps
from collections import defaultdict

# Load local .env in development
load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_KEY:
    raise RuntimeError("GEMINI_API_KEY must be set in environment or .env")

# Configure Gemini SDK
client = genai.Client(api_key=GEMINI_KEY)

app = Flask(__name__)
@app.route("/")
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({
            "reply": "Please send a message."
        }), 400

    prompt = f"""
You are an expert interview coach.

User message:
{user_message}

Give a helpful, concise interview-coaching response.
If it is an interview answer, give 2 improvement tips and an example.
If it is a question, answer clearly.
Keep the response under 160 words.
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt
        )

        reply = response.text.strip()
        reply = re.sub(r'\*+', '', reply)
        if not reply:
            reply = "The AI returned an empty response. Try again."
        return jsonify({"reply": reply})

    except Exception as e:
        app.logger.exception("Gemini API error")
        return jsonify({
            "reply": f"Gemini error: {str(e)}"
        }), 500
if __name__ == "__main__":
    print("STARTING FLASK SERVER...")
    app.run(host="127.0.0.1", port=5000, debug=True)