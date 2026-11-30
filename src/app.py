cat << 'EOF' > src/app.py
from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!doctype html>
<html>
    <head><title>SubGuard</title></head>
    <body style="font-family: sans-serif; max-width: 500px; margin: 40px auto;">
        <h2>SubGuard: Subscription Tracker</h2>
        <form method="POST">
            <label>Subscription Name:</lablel><br>
            <input type:"text" name="service" placeholder="e.g., Spotify Premium" require><br><br>
            <label>Monthly Cost ($):</label><br>
            <input type="number" step="0.01" name="cost" placeholder="11.99" require><br><br>
            <button type="submit">Add Subscription</button>
        </form>
        {% if submitted %}
            <p style="margin-top: 20px; color: green;">
                <strong>Tracked:</strong> {{ service }} - ${{ cost }}/mo
            </p>
        {% endif %}
    </body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        service = request.form.get("service")
        cost = request.form.get("cost")
        return render_template_string(HTML, submitted=True, service=service, cost=cost)
    return render_template_string(HTML, submitted=False)

if __name__ == "__main__":
    app.run(debug=True)
EOF
