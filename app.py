from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from blockchain import Blockchain
import hashlib
import json
from datetime import datetime
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "ritual-kids-secret-key-2026-change-this"

ritual_blockchain = Blockchain()


def init_db():
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect("database/users.db")
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password_hash TEXT NOT NULL,
                  ritual_coins INTEGER DEFAULT 0,
                  games_played INTEGER DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"""
    )

    c.execute(
        """CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  amount INTEGER,
                  type TEXT,
                  game TEXT,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users (id))"""
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "message": "Username and password required"})

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = sqlite3.connect("database/users.db")
        c = conn.cursor()
        c.execute(
            "INSERT INTO users (username, password_hash, ritual_coins) VALUES (?, ?, ?)",
            (username, password_hash, 100),
        )
        conn.commit()
        user_id = c.lastrowid
        conn.close()

        ritual_blockchain.add_transaction("SYSTEM", username, 100)
        ritual_blockchain.create_block()

        session["user_id"] = user_id
        session["username"] = username

        return jsonify({"success": True, "message": "Registration successful"})
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "Username already exists"})


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    conn = sqlite3.connect("database/users.db")
    c = conn.cursor()
    c.execute(
        "SELECT id, username FROM users WHERE username = ? AND password_hash = ?",
        (username, password_hash),
    )
    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        session["username"] = user[1]
        return jsonify({"success": True, "message": "Login successful"})
    else:
        return jsonify({"success": False, "message": "Invalid credentials"})


@app.route("/games")
def games():
    if "user_id" not in session:
        return redirect(url_for("index"))
    return render_template("games/games_menu.html")


@app.route("/games/memory")
def memory_game():
    if "user_id" not in session:
        return redirect(url_for("index"))
    return render_template("games/memory_game.html")


@app.route("/api/award_coins", methods=["POST"])
def award_coins():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Not logged in"})

    data = request.get_json()
    amount = data.get("amount", 0)
    game = data.get("game", "unknown")

    user_id = session["user_id"]
    username = session["username"]

    conn = sqlite3.connect("database/users.db")
    c = conn.cursor()
    c.execute(
        "UPDATE users SET ritual_coins = ritual_coins + ?, games_played = games_played + 1 WHERE id = ?",
        (amount, user_id),
    )
    c.execute(
        "INSERT INTO transactions (user_id, amount, type, game) VALUES (?, ?, ?, ?)",
        (user_id, amount, "reward", game),
    )
    conn.commit()

    c.execute("SELECT ritual_coins FROM users WHERE id = ?", (user_id,))
    new_balance = c.fetchone()[0]
    conn.close()

    ritual_blockchain.add_transaction("SYSTEM", username, amount)
    ritual_blockchain.create_block()

    return jsonify(
        {"success": True, "new_balance": new_balance, "coins_earned": amount}
    )


@app.route("/api/get_balance")
def get_balance():
    if "user_id" not in session:
        return jsonify({"balance": 0})

    conn = sqlite3.connect("database/users.db")
    c = conn.cursor()
    c.execute(
        "SELECT ritual_coins, games_played FROM users WHERE id = ?",
        (session["user_id"],),
    )
    result = c.fetchone()
    conn.close()

    return jsonify(
        {
            "balance": result[0] if result else 0,
            "games_played": result[1] if result else 0,
        }
    )


@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect("database/users.db")
    c = conn.cursor()
    c.execute(
        "SELECT username, ritual_coins, games_played FROM users ORDER BY ritual_coins DESC LIMIT 10"
    )
    leaders = c.fetchall()
    conn.close()

    return render_template("leaderboard.html", leaders=leaders)


@app.route("/blockchain")
def view_blockchain():
    return jsonify(
        {"chain": ritual_blockchain.chain, "length": len(ritual_blockchain.chain)}
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5001)
