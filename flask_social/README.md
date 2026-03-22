# MiniSocial – Flask Social Media App

A beginner-friendly mini social media web app built with **Flask**, **SQLite**, **HTML**, **CSS**, and **JavaScript**.

---

## 📁 Folder Structure

```
flask_social/
│
├── app.py                  ← Main Flask application (routes, logic)
├── requirements.txt        ← Python dependencies
├── social.db               ← SQLite database (auto-created on first run)
│
├── templates/              ← Jinja2 HTML templates
│   ├── base.html           ← Shared layout (navbar, flash messages)
│   ├── login.html          ← Login page
│   ├── signup.html         ← Registration page
│   └── feed.html           ← Main post feed (home page)
│
└── static/
    ├── css/
    │   └── style.css       ← All styles (dark theme, responsive)
    └── js/
        └── main.js         ← Character counter + flash auto-dismiss
```

---

## 🚀 How to Run

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---

## ✨ Features

| Feature              | How it works |
|----------------------|--------------|
| **Signup**           | Saves a new user with a hashed password via `werkzeug.security` |
| **Login / Logout**   | Stores `user_id` and `username` in a server-side Flask session |
| **Create post**      | Form posts to `/post`; content saved to `posts` table |
| **Feed**             | All posts joined with usernames, sorted newest-first |
| **Delete post**      | Owner-only delete via a POST form with a confirmation dialog |
| **Character limit**  | 280-char max enforced both in JS (live counter) and Python |

---

## 🗄️ Database Schema

**users**
```sql
id       INTEGER PRIMARY KEY
username TEXT UNIQUE NOT NULL
password TEXT NOT NULL          -- bcrypt hash
joined   TEXT NOT NULL          -- "YYYY-MM-DD HH:MM:SS"
```

**posts**
```sql
id         INTEGER PRIMARY KEY
user_id    INTEGER (FK → users.id)
content    TEXT NOT NULL
created_at TEXT NOT NULL
```

---

## 🔑 Key Concepts Explained

- **`app.secret_key`** – Signs the session cookie. Change this to a random string before deploying.
- **`session`** – A Flask dict stored as a signed cookie. Used to remember who is logged in.
- **`generate_password_hash` / `check_password_hash`** – Never store plain-text passwords!
- **`conn.row_factory = sqlite3.Row`** – Lets you access DB columns by name (`post["content"]`) instead of index.
- **Jinja2 `{% extends %}`** – Templates inherit from `base.html` so the navbar is written once.

---

## 🛡️ Before Going to Production

1. Change `app.secret_key` to a long random string.
2. Set `debug=False` in `app.run()`.
3. Move the database outside the project folder or use a proper database.
