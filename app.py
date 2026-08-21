from flask import Flask, request, jsonify, send_from_directory
import sqlite3
from datetime import datetime

app = Flask(__name__, static_folder='static')
DB = 'tickets.db'

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS tickets
                   (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL)''')
    conn.commit()
    conn.close()
init_db()

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')

@app.route('/api/tickets', methods=['GET'])
def get_tickets():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM tickets ORDER BY id DESC")
    tickets = [dict(row) for row in cur.fetchall()]
    conn.close()
    return jsonify(tickets), 200

@app.route('/api/tickets', methods=['POST'])
def create_ticket():
    data = request.get_json()
    status = "Open"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO tickets (subject, description, category, priority, status, created_at) VALUES (?,?,?,?,?,?)",
                (data['subject'], data['description'], data['category'], data['priority'], status, created_at))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id, **data, "status": status, "created_at": created_at}), 201

allowed = {"Open": ["In Progress", "Escalated"], "In Progress": ["Escalated", "Resolved"], "Escalated": ["Resolved"], "Resolved": ["Closed"], "Closed": []}

@app.route('/api/tickets/<int:id>/status', methods=['PATCH'])
def update_status(id):
    data = request.get_json()
    new_status = data['status']
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT status FROM tickets WHERE id=?", (id,))
    row = cur.fetchone()
    if not row: return jsonify({"error": "Ticket not found"}), 404
    current = row[0]
    if new_status not in allowed.get(current, []):
        return jsonify({"error": f"Invalid transition from {current} to {new_status}"}), 400
    cur.execute("UPDATE tickets SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Status updated"}), 200

@app.route('/api/tickets/<int:id>', methods=['DELETE'])
def delete_ticket(id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("DELETE FROM tickets WHERE id=?", (id,))
    if cur.rowcount == 0: return jsonify({"error": "Ticket not found"}), 404
    conn.commit()
    conn.close()
    return jsonify({"message": "Ticket deleted"}), 200

if __name__ == '__main__':
    app.run(debug=True)