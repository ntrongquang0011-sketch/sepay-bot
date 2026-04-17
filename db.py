import sqlite3

conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    balance INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game TEXT,
    username TEXT,
    password TEXT,
    price INTEGER,
    status TEXT DEFAULT 'available'
)
""")

conn.commit()


def add_user(user_id):
    cursor.execute("INSERT OR IGNORE INTO users (user_id, balance) VALUES (?, ?)", (str(user_id), 0))
    conn.commit()


def get_balance(user_id):
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (str(user_id),))
    row = cursor.fetchone()
    return row[0] if row else 0


def add_balance(user_id, amount):
    cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, str(user_id)))
    conn.commit()


def subtract_balance(user_id, amount):
    cursor.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, str(user_id)))
    conn.commit()


def add_account(game, username, password, price):
    cursor.execute("INSERT INTO accounts (game, username, password, price) VALUES (?, ?, ?, ?)",
                   (game, username, password, price))
    conn.commit()


def count_accounts(game):
    cursor.execute("SELECT COUNT(*) FROM accounts WHERE game = ? AND status = 'available'", (game,))
    return cursor.fetchone()[0]


def get_multiple_accounts(game, limit):
    cursor.execute("""
    SELECT id, username, password, price
    FROM accounts
    WHERE game = ? AND status = 'available'
    LIMIT ?
    """, (game, limit))
    return cursor.fetchall()


def mark_sold_by_ids(ids):
    cursor.executemany("UPDATE accounts SET status = 'sold' WHERE id = ?", [(i,) for i in ids])
    conn.commit()