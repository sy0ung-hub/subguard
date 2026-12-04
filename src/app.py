from flask import Flask, redirect, render_template_string, request, url_for, jsonify
from src.db import get_connection, init_db
from src.analyzer import summarize_subscriptions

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

    <div style="margin-top: 25px; padding: 12px; background: #f4f6f8; border-radius: 6px;">
      <strong>Monthly Total:</strong> ${{ "%.2f"|format(summary['monthly_total']) }} |
      <strong>Annualized:</strong> ${{ "%.2f"|format(summary['annual_total']) }} |
      <strong>Avg:</strong> ${{ "%.2f"|format(summary['average_cost']) }}
      {% if summary['highest'] %} | <strong>Top:</strong> {{ summary['highest'] }}{% endif %}
    </div>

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
    conn = get_connection()
    if request.method == "POST":
        service = (request.form.get("service") or "").strip()
        cost = request.form.get("cost")
        if service and cost:
            conn.execute(
                "INSERT INTO subscriptions (service, cost) VALUES (?, ?)",
                (service, float(cost))
            )
            conn.commit()
        conn.close()
        return redirect(url_for("index"))

    subs = conn.execute("SELECT id, service, cost FROM subscriptions").fetchall()
    conn.close()
    summary = summarize_subscriptions([dict(s) for s in subs])
    return render_template_string(HTML, subscriptions=subs, summary=summary)

@app.route("/api/rates", methods=["GET"])
def api_get_rates():
    conn = get_connection()
    rows = conn.execute("SELECT currency, rate, fetched_at FROM exchange_rates").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows]), 200

@app.route("/api/subscriptions", methods=["GET"])
def api_get_subscriptions():
    target_currency = request.args.get("currency", "USD").upper()
    conn = get_connection()
    subs = conn.execute("SELECT id, service, cost FROM subscriptions").fetchall()

    rate = 1.0
    if target_currency != "USD":
        rate_row = conn.execute(
            "SELECT rate FROM exchange_rates WHERE currency = ?", (target_currency,)
        ).fetchone()
        if not rate_row:
            conn.close()
            return jsonify({"error": f"Unsupported currency: {target_currency}"}), 400
        rate = rate_row["rate"]
    conn.close()

    results = []
    for s in subs:
        results.append({
            "id": s["id"],
            "service": s["service"],
            "cost": round(s["cost"] * rate, 2),
            "currency": target_currency
        })
    return jsonify(results), 200

@app.route("/api/subscriptions", methods=["POST"])
def api_add_subscription():
    data = request.get_json(silent=True) or {}
    service = (data.get("service") or "").strip()
    cost = data.get("cost")

    if not service or cost is None:
        return jsonify({"error": "Both 'service' and 'cost' are required"}), 400

    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO subscriptions (service, cost) VALUES (?, ?)",
        (service, float(cost))
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": new_id,
        "service": service,
        "cost": float(cost),
        "currency": "USD"
    }), 201

@app.route("/api/subscriptions/<int:sub_id>", methods=["DELETE"])
def api_delete_subscription(sub_id):
    conn = get_connection()
    cursor = conn.execute("DELETE FROM subscriptions WHERE id = ?", (sub_id,))
    conn.commit()
    deleted_count = cursor.rowcount
    conn.close()

    if deleted_count == 0:
        return jsonify({"error": "Subscription not found"}), 404

    return jsonify({"deleted_id": sub_id}), 200

if __name__ == "__main__":
    app.run(debug=True)