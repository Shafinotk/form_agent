import sqlite3
import os

# ---------------------------
# Ensure extracted folder exists
# ---------------------------
EXTRACTED_DIR = "extracted"
os.makedirs(EXTRACTED_DIR, exist_ok=True)  # ensure folder exists

# ---------------------------
# Save extracted form data
# ---------------------------
def save_to_sqlite(data, form_id, db_name="forms.db"):
    """
    Saves extracted form data into SQLite database.
    Each field-value pair is stored as a separate row.
    Creates the table if it doesn't exist.
    
    Args:
        data (dict): extracted form data (field-value pairs)
        form_id (int): unique form ID
        db_name (str): SQLite database filename (stored in extracted/)
    """
    # Absolute path for DB
    db_path = os.path.abspath(os.path.join(EXTRACTED_DIR, db_name))
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS forms (
            id INTEGER,
            field TEXT,
            value TEXT,
            PRIMARY KEY(id, field)
        )
    ''')

    # Insert each field-value pair
    for field, value in data.items():
        cursor.execute("""
            INSERT OR REPLACE INTO forms (id, field, value)
            VALUES (?, ?, ?)
        """, (form_id, field, value))

    conn.commit()
    conn.close()
