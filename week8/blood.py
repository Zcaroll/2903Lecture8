from flask import Flask, request, render_template_string
import requests
import re

app = Flask(__name__)

API_URL = "https://blood-group-api.wl.r.appspot.com/"

FORM_HTML = """
<!doctype html>
<title>Hospital Blood Supply</title>
<h1>Check Blood Supply</h1>
<form method="post">
  <label for="blood_type">Enter blood type (e.g. A+, O- , AB +):</label>
  <input id="blood_type" name="blood_type" required>
  <button type="submit">Check</button>
</form>

{% if error %}
  <p style="color:darkred">{{ error }}</p>
{% elif result is not none %}
  <p>Available units for <strong>{{ query }}</strong>: <strong>{{ result }}</strong></p>
{% endif %}
"""

def normalize_blood_type(raw: str) -> str | None:
    if not raw:
        return None
    s = raw.strip().upper().replace(" ", "")
    # common words -> symbols
    s = s.replace("POSITIVE", "+").replace("POS", "+")
    s = s.replace("NEGATIVE", "-").replace("NEG", "-")
    s = s.replace("PLUS", "+").replace("MINUS", "-")
    # allow input like A or A+; require sign
    # if user provided only group (A/B/AB/O) without sign, reject because sign is required
    # accept forms like "AB+" or "A-"
    if re.fullmatch(r"(A|B|AB|O)[+-]", s):
        return s
    return None

def fetch_supplies() -> dict | None:
    try:
        resp = requests.get(API_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, dict):
            # normalize keys to standard form like "A+" etc.
            return {k.strip().upper(): v for k, v in data.items()}
    except Exception:
        return None
    return None

@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    result = None
    query = None
    if request.method == "POST":
        raw = request.form.get("blood_type", "")
        normalized = normalize_blood_type(raw)
        if not normalized:
            error = "Invalid blood type. Use format like A+, A-, B+, AB-, O+ or O-."
        else:
            supplies = fetch_supplies()
            if supplies is None:
                error = "Unable to reach blood supply API. Try again later."
            else:
                query = normalized
                # API might use slightly different keys (e.g. 'A+' or 'A +'), normalize lookup
                result = supplies.get(query)
                if result is None:
                    error = f"No data available for {query}."
    return render_template_string(FORM_HTML, error=error, result=result, query=query)

if __name__ == "__main__":
    # For development on Windows run: python blood.py
    app.run(host="127.0.0.1", port=5000, debug=True)