from flask import Blueprint, request, jsonify
from services.db import get_db
from bson import ObjectId
from datetime import datetime

from flask import render_template

db = get_db()
bugs_bp = Blueprint("bugs", __name__, url_prefix="/bugs")


# 🔹 Helper to serialize MongoDB documents
def serialize_doc(doc):
    if isinstance(doc, list):
        return [serialize_doc(item) for item in doc]
    if isinstance(doc, dict):
        return {k: serialize_doc(v) for k, v in doc.items()}
    if isinstance(doc, ObjectId):
        return str(doc)
    if isinstance(doc, datetime):
        return doc.isoformat()
    return doc


# 🟢 Create Bug
@bugs_bp.route("", methods=["POST"])
def create_bug():
    data = request.get_json()

    # Validate project exists
    project_id = ObjectId(data["project_id"])
    if not db.projects.find_one({"_id": project_id}):
        return jsonify({"error": "Invalid project_id"}), 400

    # Validate users exist
    reported_by = ObjectId(data["reported_by"])
    if not db.users.find_one({"_id": reported_by}):
        return jsonify({"error": "Invalid reported_by user"}), 400

    assigned_to = None
    if "assigned_to" in data:
        assigned_to = ObjectId(data["assigned_to"])
        if not db.users.find_one({"_id": assigned_to}):
            return jsonify({"error": "Invalid assigned_to user"}), 400

    bug = {
        "project_id": project_id,
        "title": data["title"],
        "description": data.get("description"),
        "status": data.get("status", "open"),
        "priority": data.get("priority", "medium"),
        "tags": data.get("tags", []),
        "reported_by": reported_by,
        "assigned_to": assigned_to,
        "comments": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    result = db.bugs.insert_one(bug)
    bug["_id"] = result.inserted_id
    return jsonify(serialize_doc(bug)), 201


# 🟡 Get All Bugs (with filtering)
@bugs_bp.route("", methods=["GET"])
def list_bugs():
    filters = {}

    if "project_id" in request.args:
        try:
            filters["project_id"] = ObjectId(request.args["project_id"])
        except:
            return jsonify({"error": "Invalid project_id"}), 400
    if "status" in request.args:
        filters["status"] = request.args["status"]
    if "priority" in request.args:
        filters["priority"] = request.args["priority"]
    if "tags" in request.args:
        filters["tags"] = {"$in": request.args["tags"].split(",")}

    bugs = list(db.bugs.find(filters))
    return jsonify(serialize_doc(bugs)), 200


# 🟠 Get Single Bug (with expanded user/project details)
@bugs_bp.route("/<bug_id>", methods=["GET"])
def get_bug(bug_id):
    bug = db.bugs.find_one({"_id": ObjectId(bug_id)})
    if not bug:
        return jsonify({"error": "Bug not found"}), 404

    # Expand project & users
    project = db.projects.find_one({"_id": bug["project_id"]}, {"name": 1})
    reporter = db.users.find_one({"_id": bug["reported_by"]}, {"name": 1, "email": 1})
    assignee = None
    if bug.get("assigned_to"):
        assignee = db.users.find_one({"_id": bug["assigned_to"]}, {"name": 1, "email": 1})

    bug["project"] = project
    bug["reported_by"] = reporter
    bug["assigned_to"] = assignee
    return jsonify(serialize_doc(bug)), 200


# 🔵 Update Bug
@bugs_bp.route("/<bug_id>", methods=["PUT"])
def update_bug(bug_id):
    data = request.get_json()
    update_data = {k: v for k, v in data.items() if k in ["title", "description", "status", "priority", "tags", "assigned_to"]}

    if "assigned_to" in update_data:
        assigned_to = ObjectId(update_data["assigned_to"])
        if not db.users.find_one({"_id": assigned_to}):
            return jsonify({"error": "Invalid assigned_to user"}), 400
        update_data["assigned_to"] = assigned_to

    update_data["updated_at"] = datetime.utcnow()
    result = db.bugs.update_one({"_id": ObjectId(bug_id)}, {"$set": update_data})

    if result.matched_count == 0:
        return jsonify({"error": "Bug not found"}), 404
    return jsonify({"message": "Bug updated"}), 200


# 🔴 Delete Bug
@bugs_bp.route("/<bug_id>", methods=["DELETE"])
def delete_bug(bug_id):
    result = db.bugs.delete_one({"_id": ObjectId(bug_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Bug not found"}), 404
    return jsonify({"message": "Bug deleted"}), 200


# 🟣 Add Comment
@bugs_bp.route("/<bug_id>/comments", methods=["POST"])
def add_comment(bug_id):
    data = request.get_json()
    user_id = ObjectId(data["user_id"])
    if not db.users.find_one({"_id": user_id}):
        return jsonify({"error": "Invalid user"}), 400

    comment = {
        "user_id": user_id,
        "text": data["text"],
        "timestamp": datetime.utcnow()
    }
    result = db.bugs.update_one(
        {"_id": ObjectId(bug_id)},
        {"$push": {"comments": comment}, "$set": {"updated_at": datetime.utcnow()}}
    )

    if result.matched_count == 0:
        return jsonify({"error": "Bug not found"}), 404

    return jsonify({"message": "Comment added"}), 201

# ui
@bugs_bp.route("/view", methods=["GET"])
def view_bugs():
    filters = {}
    if "project_id" in request.args:
        filters["project_id"] = ObjectId(request.args["project_id"])
    bugs = list(db.bugs.find(filters))
    for bug in bugs:
        bug["_id"] = str(bug["_id"])
        bug["project_id"] = str(bug["project_id"])
    return render_template("bugs.html", bugs=bugs)


# from flask import Blueprint, request, jsonify
# from services.db import get_db
# from bson import ObjectId
# from datetime import datetime

# from bson import ObjectId

# #changing return from json to str bcoz we have extended list of comments in bugd
# def serialize_doc(doc):
#     if isinstance(doc, list):
#         return [serialize_doc(item) for item in doc]
#     if isinstance(doc, dict):
#         return {k: serialize_doc(v) for k, v in doc.items()}
#     if isinstance(doc, ObjectId):
#         return str(doc)
#     return doc

# db = get_db()
# bugs_bp = Blueprint("bugs", __name__, url_prefix="/bugs")

# # 🟢 Create Bug
# @bugs_bp.route("", methods=["POST"])
# def create_bug():
#     data = request.get_json()

#     # Validate project exists
#     project_id = ObjectId(data["project_id"])
#     if not db.projects.find_one({"_id": project_id}):
#         return jsonify({"error": "Invalid project_id"}), 400

#     # Validate users exist
#     reported_by = ObjectId(data["reported_by"])
#     if not db.users.find_one({"_id": reported_by}):
#         return jsonify({"error": "Invalid reported_by user"}), 400

#     assigned_to = None
#     if "assigned_to" in data:
#         assigned_to = ObjectId(data["assigned_to"])
#         if not db.users.find_one({"_id": assigned_to}):
#             return jsonify({"error": "Invalid assigned_to user"}), 400

#     bug = {
#         "project_id": project_id,
#         "title": data["title"],
#         "description": data.get("description"),
#         "status": data.get("status", "open"),
#         "priority": data.get("priority", "medium"),
#         "tags": data.get("tags", []),
#         "reported_by": reported_by,
#         "assigned_to": assigned_to,
#         "comments": [],
#         "created_at": datetime.utcnow(),
#         "updated_at": datetime.utcnow()
#     }
#     result = db.bugs.insert_one(bug)
#     bug["_id"] = str(result.inserted_id)
#     bug["project_id"] = str(bug["project_id"])
#     bug["reported_by"] = str(bug["reported_by"])
#     bug["assigned_to"] = str(bug["assigned_to"]) if bug["assigned_to"] else None
#     return jsonify(bug), 201

# @bugs_bp.route("", methods=["GET"])
# def list_bugs():
#     filters = {}

#     # filter by project_id
#     if "project_id" in request.args:
#         try:
#             filters["project_id"] = ObjectId(request.args["project_id"])
#         except:
#             return jsonify({"error": "Invalid project_id"}), 400

#     # filter by status
#     if "status" in request.args:
#         filters["status"] = request.args["status"]

#     # filter by priority
#     if "priority" in request.args:
#         filters["priority"] = request.args["priority"]

#     # filter by tags (support multiple via comma-separated)
#     if "tags" in request.args:
#         tags = request.args["tags"].split(",")  # e.g., ?tags=ui,backend
#         filters["tags"] = {"$in": tags}

#     # fetch and serialize bugs
#     bugs = [serialize_doc(bug) for bug in db.bugs.find(filters)]

#     return jsonify(bugs), 200


# # # 🟡 Get All Bugs (with filtering)
# # @bugs_bp.route("", methods=["GET"])
# # def list_bugs():
# #     filters = {}

# #     # filter by project_id
# #     if "project_id" in request.args:
# #         try:
# #             filters["project_id"] = ObjectId(request.args["project_id"])
# #         except:
# #             return jsonify({"error": "Invalid project_id"}), 400

# #     # filter by status
# #     if "status" in request.args:
# #         filters["status"] = request.args["status"]

# #     # filter by priority
# #     if "priority" in request.args:
# #         filters["priority"] = request.args["priority"]

# #     # filter by tags (support multiple via comma-separated)
# #     if "tags" in request.args:
# #         filters["tags"] = request.args["tag"]
# #         # filters["tags"] = {"$in": request.args["tags"].split(",")}

# #     bugs = []
# #     for bug in db.bugs.find(filters):
# #         bug["_id"] = str(bug["_id"])
# #         bug["project_id"] = str(bug["project_id"])
# #         bug["reported_by"] = str(bug["reported_by"])
# #         bug["assigned_to"] = str(bug["assigned_to"]) if bug["assigned_to"] else None
# #         bugs.append(bug)

# #     return jsonify(bugs), 200


# # # 🟡 Get All Bugs (with filtering)
# # @bugs_bp.route("", methods=["GET"])
# # def list_bugs():
# #     filters = {}
# #     if "project_id" in request.args:
# #         filters["project_id"] = ObjectId(request.args["project_id"])
# #     if "status" in request.args:
# #         filters["status"] = request.args["status"]
# #     if "priority" in request.args:
# #         filters["priority"] = request.args["priority"]
# #     if "tag" in request.args:
# #         filters["tags"] = request.args["tag"]

# #     bugs = []
# #     for bug in db.bugs.find(filters):
# #         bug["_id"] = str(bug["_id"])
# #         bug["project_id"] = str(bug["project_id"])
# #         bug["reported_by"] = str(bug["reported_by"])
# #         bug["assigned_to"] = str(bug["assigned_to"]) if bug["assigned_to"] else None
# #         bugs.append(bug)
# #     return jsonify(bugs), 200


# # 🟠 Get Single Bug (with expanded user/project details)
# @bugs_bp.route("/<bug_id>", methods=["GET"])
# def get_bug(bug_id):
#     bug = db.bugs.find_one({"_id": ObjectId(bug_id)})
#     if not bug:
#         return jsonify({"error": "Bug not found"}), 404

#     # Expand project & users
#     project = db.projects.find_one({"_id": bug["project_id"]}, {"name": 1})
#     reporter = db.users.find_one({"_id": bug["reported_by"]}, {"name": 1, "email": 1})
#     assignee = None
#     if bug.get("assigned_to"):
#         assignee = db.users.find_one({"_id": bug["assigned_to"]}, {"name": 1, "email": 1})

#     bug["_id"] = str(bug["_id"])
#     bug["project"] = {"_id": str(project["_id"]), "name": project["name"]} if project else None
#     bug["reported_by"] = {"_id": str(reporter["_id"]), "name": reporter["name"], "email": reporter["email"]}
#     bug["assigned_to"] = {"_id": str(assignee["_id"]), "name": assignee["name"], "email": assignee["email"]} if assignee else None
#     bug["comments"] = [
#         {
#             "user": str(c["user_id"]),
#             "text": c["text"],
#             "timestamp": c["timestamp"].isoformat()
#         } for c in bug.get("comments", [])
#     ]
#     return jsonify(bug), 200


# # 🔵 Update Bug
# @bugs_bp.route("/<bug_id>", methods=["PUT"])
# def update_bug(bug_id):
#     data = request.get_json()
#     update_data = {k: v for k, v in data.items() if k in ["title", "description", "status", "priority", "tags", "assigned_to"]}
#     if "assigned_to" in update_data:
#         assigned_to = ObjectId(update_data["assigned_to"])
#         if not db.users.find_one({"_id": assigned_to}):
#             return jsonify({"error": "Invalid assigned_to user"}), 400
#         update_data["assigned_to"] = assigned_to
#     update_data["updated_at"] = datetime.utcnow()

#     result = db.bugs.update_one({"_id": ObjectId(bug_id)}, {"$set": update_data})
#     if result.matched_count == 0:
#         return jsonify({"error": "Bug not found"}), 404
#     return jsonify({"message": "Bug updated"}), 200


# # 🔴 Delete Bug
# @bugs_bp.route("/<bug_id>", methods=["DELETE"])
# def delete_bug(bug_id):
#     result = db.bugs.delete_one({"_id": ObjectId(bug_id)})
#     if result.deleted_count == 0:
#         return jsonify({"error": "Bug not found"}), 404
#     return jsonify({"message": "Bug deleted"}), 200


# # 🟣 Add Comment
# @bugs_bp.route("/<bug_id>/comments", methods=["POST"])
# def add_comment(bug_id):
#     data = request.get_json()
#     user_id = ObjectId(data["user_id"])
#     if not db.users.find_one({"_id": user_id}):
#         return jsonify({"error": "Invalid user"}), 400

#     comment = {
#         "user_id": user_id,
#         "text": data["text"],
#         "timestamp": datetime.utcnow()
#     }
#     result = db.bugs.update_one(
#         {"_id": ObjectId(bug_id)},
#         {"$push": {"comments": comment}, "$set": {"updated_at": datetime.utcnow()}}
#     )
#     if result.matched_count == 0:
#         return jsonify({"error": "Bug not found"}), 404
#     return jsonify({"message": "Comment added"}), 201
