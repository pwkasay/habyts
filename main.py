from flask import Flask
from database import init_db
from routes import register_routes

app = Flask(__name__)

# Register all routes
register_routes(app)

if __name__ == "__main__":
    init_db()
    print("\n🌙 Weekly Pulse Tracker starting...")
    print("📍 Open your browser to: http://localhost:5000")
    print("💾 Data saved to: habits.db")
    print("\n")
    app.run(debug=True, port=5000)
