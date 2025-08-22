from services.db import get_db
from datetime import datetime
from bson import ObjectId

db = get_db()

def seed_data():
    # Users
    users = [
        {"_id": ObjectId(), "name": "Alice Johnson", "email": "alice@example.com", "role": "QA", "created_at": datetime.utcnow()},
        {"_id": ObjectId(), "name": "Bob Smith", "email": "bob@example.com", "role": "Developer", "created_at": datetime.utcnow()},
        {"_id": ObjectId(), "name": "Charlie Brown", "email": "charlie@example.com", "role": "PM", "created_at": datetime.utcnow()}
    ]
    db.users.insert_many(users)

    # Projects
    project = {
        "_id": ObjectId(),
        "name": "E-commerce Website",
        "repo_url": "https://github.com/team/project",
        "team_members": [users[0]["_id"], users[1]["_id"]],
        "created_at": datetime.utcnow()
    }
    db.projects.insert_one(project)

    # Bugs
    bug = {
        "_id": ObjectId(),
        "title": "Null pointer exception in login",
        "description": "Occurs when submitting empty form",
        "status": "open",
        "priority": "high",
        "project_id": project["_id"],
        "reported_by": users[0]["_id"],
        "assigned_to": users[1]["_id"],
        "tags": ["login", "backend", "exception"],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "comments": [
            {
                "_id": ObjectId(),
                "user_id": users[1]["_id"],
                "comment": "Confirmed, needs fix",
                "timestamp": datetime.utcnow()
            }
        ]
    }
    db.bugs.insert_one(bug)

    print("Sample data seeded successfully")

if __name__ == "__main__":
    seed_data()
