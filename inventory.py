"""SQLite inventory + usage tracking; all quantities are grams."""
import sqlite3
from datetime import date
from pathlib import Path

DEFAULT_DB = Path(__file__).with_name('food_rescue.db')


def connect(db_path=DEFAULT_DB):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute('PRAGMA foreign_keys = ON')
    return connection


def init_db(db_path=DEFAULT_DB):
    with connect(db_path) as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS food_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                grams INTEGER NOT NULL CHECK(grams >= 0),
                use_by TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS cooking_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recipe_name TEXT NOT NULL,
                used_grams INTEGER NOT NULL CHECK(used_grams > 0),
                cooked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        ''')


def add_food(name, grams, use_by, db_path=DEFAULT_DB):
    name = name.strip()
    if not name or len(name) > 80:
        raise ValueError('Food name must contain 1 to 80 characters.')
    if not isinstance(grams, int) or grams <= 0:
        raise ValueError('Quantity must be a positive whole number of grams.')
    date.fromisoformat(str(use_by))
    with connect(db_path) as conn:
        return conn.execute(
            'INSERT INTO food_items(name, grams, use_by) VALUES (?, ?, ?)',
            (name, grams, str(use_by))
        ).lastrowid


def list_food(db_path=DEFAULT_DB):
    with connect(db_path) as conn:
        return [dict(row) for row in conn.execute(
            'SELECT id, name, grams, use_by FROM food_items WHERE grams > 0 ORDER BY use_by, id'
        ).fetchall()]


def urgency(use_by, today=None):
    today = today or date.today()
    days = (date.fromisoformat(str(use_by)) - today).days
    if days < 0:
        return 'Past date — inspect/discard'
    if days <= 1:
        return 'Use soon'
    if days <= 3:
        return 'Plan this week'
    return 'Later'


def validate_usage(uses, food_items):
    """Check IDs, units and stock; returns canonical {id: grams}."""
    stock = {int(item['id']): item for item in food_items}
    totals = {}
    for use in uses:
        food_id = int(use.item_id)
        grams = int(use.grams)
        if grams <= 0 or food_id not in stock:
            raise ValueError('AI suggested an unknown ingredient or invalid amount.')
        totals[food_id] = totals.get(food_id, 0) + grams
    if not totals:
        raise ValueError('AI did not use any tracked ingredients.')
    for food_id, grams in totals.items():
        if grams > stock[food_id]['grams']:
            raise ValueError('AI recipe requests more grams than available in stock.')
    return totals


def record_cooking(recipe_name, uses, db_path=DEFAULT_DB):
    """Atomic deduction, protecting against stale stock and double submission."""
    if not recipe_name or len(recipe_name) > 120:
        raise ValueError('Invalid recipe name.')
    with connect(db_path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        rows = conn.execute('SELECT id, name, grams, use_by FROM food_items WHERE grams > 0').fetchall()
        stock = [dict(row) for row in rows]
        totals = validate_usage(uses, stock)
        for item_id, grams in totals.items():
            conn.execute('UPDATE food_items SET grams = grams - ? WHERE id = ?', (grams, item_id))
        total_grams = sum(totals.values())
        conn.execute('INSERT INTO cooking_log(recipe_name, used_grams) VALUES (?, ?)',
                     (recipe_name, total_grams))
        return total_grams


def summary(db_path=DEFAULT_DB):
    with connect(db_path) as conn:
        total = conn.execute('SELECT COALESCE(SUM(used_grams), 0) AS total FROM cooking_log').fetchone()['total']
        sessions = conn.execute('SELECT COUNT(*) AS n FROM cooking_log').fetchone()['n']
        return {'tracked_grams_used': total, 'meals_logged': sessions}
