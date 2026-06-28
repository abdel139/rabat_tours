import sqlite3

DB_NAME = 'database.db'

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def get_user_by_id(user_id):
    """Retrieves a user by their unique ID."""
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return user

def get_user_by_email(email):
    """Retrieves a user by their email address."""
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return user

def create_user(first_name, last_name, email, password, role, languages_str):
    """Inserts a new user into the database."""
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO users (first_name, last_name, email, password, role, languages) VALUES (?, ?, ?, ?, ?, ?)',
        (first_name, last_name, email, password, role, languages_str)
    )
    conn.commit()
    conn.close()

def get_guides_count():
    """Counts the total number of registered guides."""
    conn = get_db_connection()
    count = conn.execute("SELECT COUNT(*) as count FROM users WHERE role = 'guide'").fetchone()['count']
    conn.close()
    return count

def get_participants_count():
    """Counts the total number of registered participants."""
    conn = get_db_connection()
    count = conn.execute("SELECT COUNT(*) as count FROM users WHERE role = 'participant'").fetchone()['count']
    conn.close()
    return count

def get_all_guides_with_tours():
    """Retrieves a list of all guides, embedding their created tours."""
    conn = get_db_connection()
    guides_cursor = conn.execute("SELECT id, first_name, last_name, email, languages FROM users WHERE role = 'guide'")
    guides_list = [dict(row) for row in guides_cursor.fetchall()]
    for guide in guides_list:
        tours_cursor = conn.execute(
            "SELECT id, title, duration, meeting_point, max_participants FROM tours WHERE guide_id = ?", 
            (guide['id'],)
        )
        guide['tours'] = [dict(row) for row in tours_cursor.fetchall()]
    conn.close()
    return guides_list


def update_profile_photo(user_id, filename):
    conn = get_db_connection()
    conn.execute('UPDATE users SET profile_photo = ? WHERE id = ?', (filename, user_id))
    conn.commit()
    conn.close()

def update_user_profile(user_id, first_name, last_name):
    conn = get_db_connection()
    conn.execute('UPDATE users SET first_name = ?, last_name = ? WHERE id = ?', (first_name, last_name, user_id))
    conn.commit()
    conn.close()