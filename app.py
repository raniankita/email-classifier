from flask import Flask, request, jsonify
from classifier import classify_email

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/classify")
def classify():
    data = request.get_json(silent=True) or {}
    text = (data.get("email") or "").strip()

    if not text:
        return jsonify({"error": "'email' field is required"}), 400
    if len(text) > 5000:
        return jsonify({"error": "email too long (max 5000 chars)"}), 413

    try:
        result = classify_email(text)
        return jsonify(result.model_dump())
    except Exception:
        app.logger.exception("classification failed")
        return jsonify({"error": "classification failed, try again"}), 502

if __name__ == "__main__":
    app.run(debug=True)