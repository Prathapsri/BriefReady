from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, jsonify
from analyzer import analyze_request
import os

app = Flask(__name__)

MAX_REQUEST_LENGTH = 12000

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    text = data.get("request", "").strip()

    if not text:
        return jsonify({
            "error": "Please enter a project request."
        }), 400

    if len(text) > MAX_REQUEST_LENGTH:
        return jsonify({
            "error": "Request is too long. "
                     "Please keep it under 12000 characters."
        }), 400

    try:
        result = analyze_request(text)
        result = result.model_dump()
        result["original_request"] = text
        return jsonify(result)

    except Exception:
        app.logger.exception("Analysis failed")
        return jsonify({
            "error": "Analysis failed. Please try again."
        }), 500

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    })

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )