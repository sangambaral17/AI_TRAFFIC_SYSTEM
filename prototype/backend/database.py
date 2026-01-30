"""
Database configuration and schema for AITMS Phase-1 Prototype
"""
import sqlite3
from datetime import datetime
from pathlib import Path

# Database file location
DB_PATH = Path(__file__).parent.parent / "data" / "incidents.db"

def get_connection():
    """Get database connection"""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

def init_database():
    """Initialize database schema"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Incidents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_number TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT NOT NULL,
            location_address TEXT NOT NULL,
            location_lat REAL NOT NULL,
            location_lon REAL NOT NULL,
            description TEXT NOT NULL,
            reported_by TEXT NOT NULL,
            reported_at TEXT DEFAULT CURRENT_TIMESTAMP,
            resolved_at TEXT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Resources table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_number TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            name TEXT NOT NULL,
            station_name TEXT NOT NULL,
            station_lat REAL NOT NULL,
            station_lon REAL NOT NULL,
            current_lat REAL NOT NULL,
            current_lon REAL NOT NULL,
            status TEXT NOT NULL,
            capabilities TEXT,
            contact_number TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Assignments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            resource_id INTEGER NOT NULL,
            assigned_at TEXT DEFAULT CURRENT_TIMESTAMP,
            arrived_at TEXT NULL,
            completed_at TEXT NULL,
            distance_km REAL,
            estimated_time_min INTEGER,
            FOREIGN KEY (incident_id) REFERENCES incidents(id),
            FOREIGN KEY (resource_id) REFERENCES resources(id)
        )
    """)
    
    # Audit logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            user TEXT NOT NULL,
            action TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id INTEGER,
            details TEXT,
            ip_address TEXT
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"✓ Database initialized at {DB_PATH}")

def reset_database():
    """Reset database (for development)"""
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_database()

if __name__ == "__main__":
    init_database()
