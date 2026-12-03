from flask import Flask, redirect, render_template_string, request, url_for
from src.db import get_connection, init_db

app = Flask(__name__)
init_db()

HTML = """
<!doctype html>
<html>
  <head><title>SubGuard</title></head>
  <body style="font-family: sans-serif; max-width: 550px; margin: 40px auto;">
    <h2>SubGuard: Subscription Tracker</h2>
    <form method="POST">
      <label>Subscription Name:</label><br>
      <input type="text" name="service" placeholder="e.g., Spotify Premium" required><br><br>
      <label>Monthly Cost ($):</label><br>
      <input type="number" step="0.01" name="cost" placeholder="11.99" required><br><br>
      <button type="submit">Add Subscription</button>
    </form>

    {% if subscriptions %}
      <h3 style="margin-top: 30px;">Saved Subscriptions</h3>
      <ul>
        {% for sub in subscriptions %}
          <li><strong>{{ sub['service'] }}</strong> — ${{ "%.2f"|format(sub['cost']) }}/mo</li>
        {% endfor %}
      </ul>
    {% endif %}
  </body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        service = request.form.get("service")
        cost = float(request.form.get("cost"))
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO subscriptions (service, cost) VALUES (?, ?)",
                (service, cost),
            )
            conn.commit()
        return redirect(url_for("index"))

    with get_connection() as conn:
        subscriptions = conn.execute(
            "SELECT service, cost FROM subscriptions ORDER BY id DESC"
        ).fetchall()

    return render_template_string(HTML, subscriptions=subscriptions)


if __name__ == "__main__":
    app.run(debug=True)