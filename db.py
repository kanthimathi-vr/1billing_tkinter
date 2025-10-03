import sqlite3
import os

DB_NAME = "billing_system.db"

def connect_db():
    """Connect to the SQLite database."""
    return sqlite3.connect(DB_NAME)

def create_tables():
    """Create invoices and invoice_items tables if they do not exist."""
    conn = connect_db()
    cursor = conn.cursor()

    # Create invoices table with payment tracking
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            customer_gstin TEXT NOT NULL,
            date TEXT NOT NULL,
            subtotal REAL NOT NULL,
            gst_total REAL NOT NULL,
            total_amount REAL NOT NULL,
            amount_paid REAL DEFAULT 0,
            balance_due REAL DEFAULT 0
        )
    """)

    # Create invoice_items table for storing course/items
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            rate REAL NOT NULL,
            tax_percent REAL NOT NULL,
            FOREIGN KEY(invoice_id) REFERENCES invoices(invoice_id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()

def initialize_database():
    """Initialize DB: create tables if file missing or tables are missing."""
    if not os.path.exists(DB_NAME):
        print("[INFO] Database file not found. Creating new database.")
        create_tables()
    else:
        # Even if DB file exists, ensure tables exist
        create_tables()

# Automatically initialize on import
initialize_database()
