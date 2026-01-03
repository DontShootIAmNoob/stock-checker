from flask import Flask, request, render_template_string
import requests
from bs4 import BeautifulSoup
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

app = Flask(__name__)

saved_url = None
last_status = "Not checked yet"
last_checked = "—"

HTML = """
<!doctype html>
<html>
<head>
  <title>Stock Checker</title>
  <style>
    body { font-family: Arial; padding: 20px; }
    input, button { padding: 10px; width: 100%; max-width: 500px; }
    .status-box { margin-top: 25px; padding: 15px; background:#f3f3f3; border-radius: 10px; }
  </style>
</head>
<body>

<h2>Product Stock Checker</h2>

<form method="POST">
  <input name="url" placeholder="Paste product link" value="{{ current_url or '' }}" required />
  <br><br>
  <button type="submit">Save & Check Now</button>
</form>

<div class="status-box">
  <p><b>Current link:</b> {{ current_url or 'None saved yet' }}</p>
  <p><b>Status:</b> {{ status }}</p>
  <p><b>Last checked:</b> {{ checked }}</p>
</div>

</body>
</html>
"""

def check_stock(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    page = requests.get(url, headers=headers, timeout=10)

    soup = BeautifulSoup(page.text, "html.parser")
    text = soup.get_text(" ", strip=True).lower()

    sold_keywords = [
        "sold out",
        "out of stock",
        "currently unavailable",
        "unavailable",
        '"availability":"outofstock"',
    ]

    for word in sold_keywords:
        if word in text:
            return "❌ SOLD OUT"

    return "✅ AVAILABLE"

from flask import Flask, request, render_template_string

def auto_check():
    global last_status, last_checked, saved_url
    if saved_url:
        try:
            last_status = check_stock(saved_url)
            last_checked = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print("Checked automatically:", last_status)
        except Exception as e:
            last_status = f"⚠️ Error: {e}"

@app.route("/", methods=["GET", "POST"])
def home():
    global saved_url, last_status, last_checked

    if request.method == "POST":
        saved_url = request.form.get("url")
        last_status = check_stock(saved_url)
        last_checked = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return render_template_string(
        HTML,
        current_url=saved_url,
        status=last_status,
        checked=last_checked
    )

if __name__ == "__main__":
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=auto_check, trigger="interval", hours=1)
    scheduler.start()

    app.run(debug=True, use_reloader=False)
