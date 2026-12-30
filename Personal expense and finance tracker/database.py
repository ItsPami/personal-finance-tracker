
import sqlite3

def get_connection():
    connection = sqlite3.connect("finance.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            transaction_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
            ON DELETE CASCADE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            monthly_limit REAL NOT NULL,
            month TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
            ON DELETE CASCADE,
            UNIQUE(user_id, category, month)
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            goal_name TEXT NOT NULL,
            target_amount REAL NOT NULL,
            saved_amount REAL DEFAULT 0,
            target_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()

def add_user(username, password_hash):
    connection = get_connection()

    try:
        connection.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_user(username):
    connection = get_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    ).fetchone()

    connection.close()
    return user


def delete_user(user_id):
    connection = get_connection()

    cursor = connection.execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )

    connection.commit()
    deleted = cursor.rowcount > 0

    connection.close()
    return deleted


def add_transaction(user_id, transaction_type, amount, category, description, transaction_date):
    connection = get_connection()

    connection.execute("""
        INSERT INTO transactions
        (user_id, transaction_type, amount, category, description, transaction_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, transaction_type, amount, category, description, transaction_date))

    connection.commit()
    connection.close()


def get_transactions(user_id):
    connection = get_connection()

    transactions = connection.execute("""
        SELECT * FROM transactions
        WHERE user_id = ?
        ORDER BY transaction_date DESC, id DESC
    """, (user_id,)).fetchall()

    connection.close()
    return transactions


def update_transaction(transaction_id, user_id, transaction_type, amount, category, description, transaction_date):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE transactions
        SET transaction_type = ?, amount = ?, category = ?,
            description = ?, transaction_date = ?
        WHERE id = ? AND user_id = ?
    """, (transaction_type, amount, category, description, transaction_date, transaction_id, user_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_transaction(transaction_id, user_id):
    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM transactions
        WHERE id = ? AND user_id = ?
    """, (transaction_id, user_id))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted

def add_budget(user_id, category, monthly_limit, month):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO budgets (user_id, category, monthly_limit, month)
            VALUES (?, ?, ?, ?)
        """, (user_id, category, monthly_limit, month))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_budgets(user_id, month):
    connection = get_connection()

    budgets = connection.execute("""
        SELECT * FROM budgets
        WHERE user_id = ? AND month = ?
    """, (user_id, month)).fetchall()

    connection.close()
    return budgets


def update_budget(budget_id, user_id, monthly_limit):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE budgets
        SET monthly_limit = ?
        WHERE id = ? AND user_id = ?
    """, (monthly_limit, budget_id, user_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_budget(budget_id, user_id):
    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM budgets
        WHERE id = ? AND user_id = ?
    """, (budget_id, user_id))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted

def add_goal(user_id, goal_name, target_amount, saved_amount, target_date):
    connection = get_connection()

    connection.execute("""
        INSERT INTO savings_goals
        (user_id, goal_name, target_amount, saved_amount, target_date)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, goal_name, target_amount, saved_amount, target_date))

    connection.commit()
    connection.close()


def get_goals(user_id):
    connection = get_connection()

    goals = connection.execute("""
        SELECT * FROM savings_goals
        WHERE user_id = ?
    """, (user_id,)).fetchall()

    connection.close()
    return goals


def update_goal(goal_id, user_id, goal_name, target_amount, saved_amount, target_date):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE savings_goals
        SET goal_name = ?, target_amount = ?,
            saved_amount = ?, target_date = ?
        WHERE id = ? AND user_id = ?
    """, (goal_name, target_amount, saved_amount, target_date, goal_id, user_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_goal(goal_id, user_id):
    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM savings_goals
        WHERE id = ? AND user_id = ?
    """, (goal_id, user_id))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted