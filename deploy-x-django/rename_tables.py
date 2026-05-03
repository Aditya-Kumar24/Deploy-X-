import sqlite3
import os

db_path = 'db.sqlite3'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

tables_to_rename = [
    ('chai_otp', 'deploy_x_otp'),
    ('chai_customuser', 'deploy_x_customuser'),
    ('chai_customuser_groups', 'deploy_x_customuser_groups'),
    ('chai_customuser_user_permissions', 'deploy_x_customuser_user_permissions'),
    ('chai_activitylog', 'deploy_x_activitylog'),
    ('chai_contribution', 'deploy_x_contribution'),
    ('chai_trackedrepo', 'deploy_x_trackedrepo'),
]

try:
    for old_name, new_name in tables_to_rename:
        print(f"Renaming {old_name} to {new_name}...")
        cursor.execute(f"ALTER TABLE {old_name} RENAME TO {new_name}")
    
    conn.commit()
    print("All tables renamed successfully!")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
