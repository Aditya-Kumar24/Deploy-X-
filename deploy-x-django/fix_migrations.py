import sqlite3
import os

db_path = 'db.sqlite3'
if not os.path.exists(db_path):
    print("Database not found!")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    print("Updating django_migrations table...")
    cursor.execute("UPDATE django_migrations SET app = 'deploy_x' WHERE app = 'chai'")
    print(f"Updated {cursor.rowcount} rows in django_migrations.")
    
    conn.commit()
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
