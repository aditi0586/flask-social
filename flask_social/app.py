from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your-secret-key-change-this-in-production"

DB_PATH = "social.db"


# ── Database helpers ──────────────────────────────────────────────────────────

def get_db():
    """Open a database connection and return it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us access columns by name
    return conn


def init_db():
    """Create tables if they don't exist yet."""
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT    UNIQUE NOT NULL,
                password TEXT    NOT NULL,
                joined   TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS posts (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL,
                content    TEXT    NOT NULL,
                created_at TEXT    NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Home feed – show all posts, newest first."""
    if "user_id" not in session:
        return redirect(url_for("login"))

    with get_db() as conn:
        posts = conn.execute("""
            SELECT posts.id, posts.content, posts.created_at,
                   users.username
            FROM   posts
            JOIN   users ON posts.user_id = users.id
            ORDER  BY posts.created_at DESC
        """).fetchall()

        user = conn.execute(
            "SELECT * FROM users WHERE id = ?", (session["user_id"],)
        ).fetchone()

    return render_template("feed.html", posts=posts, user=user)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    """Register a new account."""
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if not username or not password:
            flash("Username and password are required.", "error")
            return render_template("signup.html")

        if len(username) < 3:
            flash("Username must be at least 3 characters.", "error")
            return render_template("signup.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("signup.html")

        hashed = generate_password_hash(password)
        joined = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (username, password, joined) VALUES (?, ?, ?)",
                    (username, hashed, joined)
                )
                conn.commit()
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already taken. Try another one.", "error")

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log in an existing user."""
    if "user_id" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"]   = user["id"]
            session["username"]  = user["username"]
            flash(f"Welcome back, {username}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Clear the session and redirect to login."""
    session.clear()
    flash("You've been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/post", methods=["POST"])
def create_post():
    """Create a new text post."""
    if "user_id" not in session:
        return redirect(url_for("login"))

    content = request.form.get("content", "").strip()

    if not content:
        flash("Post content cannot be empty.", "error")
        return redirect(url_for("index"))

    if len(content) > 280:
        flash("Posts can be at most 280 characters.", "error")
        return redirect(url_for("index"))

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_db() as conn:
        conn.execute(
            "INSERT INTO posts (user_id, content, created_at) VALUES (?, ?, ?)",
            (session["user_id"], content, created_at)
        )
        conn.commit()

    return redirect(url_for("index"))


@app.route("/delete/<int:post_id>", methods=["POST"])
def delete_post(post_id):
    """Delete a post (only the owner can delete)."""
    if "user_id" not in session:
        return redirect(url_for("login"))

    with get_db() as conn:
        post = conn.execute(
            "SELECT * FROM posts WHERE id = ?", (post_id,)
        ).fetchone()

        if post and post["user_id"] == session["user_id"]:
            conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
            conn.commit()
            flash("Post deleted.", "info")
        else:
            flash("You can only delete your own posts.", "error")

    return redirect(url_for("index"))


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
