from services.db import get_db

db = get_db()

def create_indexes():
    # 🟢 User indexes
    # Email should be unique (fast lookup + prevent duplicates)
    db.users.create_index("email", unique=True)
    # Role might be used for filtering (e.g., "tester", "developer")
    db.users.create_index("role")

    # 🟠 Project indexes
    # Name for searching/filtering
    db.projects.create_index("name")
    # Repo URL should be unique
    db.projects.create_index("repo_url", unique=True)
    # Team members array (multikey index)
    db.projects.create_index("team_members")

    # 🔴 Bug indexes
    db.bugs.create_index("status")
    db.bugs.create_index("priority")
    db.bugs.create_index("project_id")
    db.bugs.create_index("tags")   # multikey index for tags array

    print("✅ All indexes created successfully")

if __name__ == "__main__":
    create_indexes()


# from services.db import get_db

# db = get_db()

# def create_indexes():
#     db.bugs.create_index([("status", 1)])
#     db.bugs.create_index([("priority", 1)])
#     db.bugs.create_index([("project_id", 1)])
#     db.bugs.create_index([("tags", 1)])
#     print("Indexes created successfully")

# if __name__ == "__main__":
#     create_indexes()
