from flask import Flask, request, jsonify, render_template
from llm_handler import ask_llm

app = Flask(__name__)

logs = []

@app.route('/webhook', methods=['POST', 'GET'])
def handle_webhook():
    """
    Handle Jira webhook events.
    Extracts only issue title + description and sends to LLM.
    """
    if request.method == 'GET':
        return jsonify({"status": "Webhook is running"}), 200

    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    event_type = data.get('webhookEvent') or data.get('event')
    print(f"Webhook Received\n🔹 Event Type: {event_type}")

    title, description = None, None

    # Handle Jira issue events
    if event_type in ["jira:issue_created", "jira:issue_updated"]:
        issue = data.get('issue', {})
        fields = issue.get('fields', {})
        title = fields.get('summary')
        description = fields.get('description')

    # 🔗 Call LLM only with title and description
    llm_analysis = None
    if title or description:
        llm_analysis = ask_llm(
            title or "Untitled",
            description or "No description provided"
        )
        print("LLM Analysis:\n", llm_analysis)

    # Store in logs (keep only latest 20)
    logs.insert(0, {
        "event_type": event_type,
        "title": title,
        "description": description,
        "llm_analysis": llm_analysis
    })
    logs[:] = logs[:20]

    # Build minimal response (no webhook schema leakage)
    response_payload = {
        "title": title,
        "description": description,
        "llm_analysis": llm_analysis
    }

    return jsonify(response_payload), 200


@app.route('/logs')
def show_logs():
    """Render logs in an HTML page"""
    return render_template("logs.html", logs=logs)


if __name__ == '__main__':
    app.run(port=5000, debug=True)
