from flask import Blueprint, request, jsonify
from services.db import get_db
from bson import ObjectId
from datetime import datetime
from utils.serializers import serialize_doc

from flask import render_template #ui

db = get_db()
projects_bp = Blueprint("projects", __name__, url_prefix="/projects")

# 🟢 Create Project
@projects_bp.route("", methods=["POST"])
def create_project():
    data = request.get_json()
     # Convert IDs to ObjectId
    team_members = [ObjectId(uid) for uid in data.get("team_members", [])]

    # 🔎 Validate all team members exist in users collection
    existing_users = db.users.count_documents({"_id": {"$in": team_members}})
    if existing_users != len(team_members):
        return jsonify({"error": "One or more team members do not exist"}), 400
    
    project = {
        "name": data.get("name"),
        "repo_url": data.get("repo_url"),
        "team_members": team_members,
        "created_at": datetime.utcnow()
    }
    result = db.projects.insert_one(project)
    project["_id"] = result.inserted_id  # keep as ObjectId
    project = serialize_doc(project)
    return jsonify(project), 201

    # project["_id"] = str(result.inserted_id)
    # project["team_members"] = [str(uid) for uid in project["team_members"]]
    # return jsonify(project), 201

# 🟡 Get Project with User Details
@projects_bp.route("/<project_id>/details", methods=["GET"])
def get_project_with_details(project_id):
    project = db.projects.find_one({"_id": ObjectId(project_id)})
    if not project:
        return jsonify({"error": "Project not found"}), 404

    project["_id"] = str(project["_id"])
    project["team_members"] = [
        {
            "_id": str(u["_id"]),
            "name": u["name"],
            "email": u["email"],
            "role": u["role"]
        }
        for u in db.users.find({"_id": {"$in": project.get("team_members", [])}})
    ]

    return jsonify(project), 200

#add UI routes


# 👀 Show all projects
@projects_bp.route("/view", methods=["GET"])
def view_projects():
    projects = list(db.projects.find())
    for p in projects:
        p["_id"] = str(p["_id"])
        p["team_members"] = [str(uid) for uid in p.get("team_members", [])]
    return render_template("projects.html", projects=projects)

# 👀 Show project details with users
@projects_bp.route("/<project_id>/view", methods=["GET"])
def view_project_details(project_id):
    project = db.projects.find_one({"_id": ObjectId(project_id)})
    if not project:
        return "Project not found", 404

    project["_id"] = str(project["_id"])
    project["team_members"] = list(db.users.find({"_id": {"$in": project.get("team_members", [])}}))
    return render_template("project_details.html", project=project)



# # 🟡 Get Project with User Details
# @projects_bp.route("/<project_id>", methods=["GET"])
# def get_project(project_id):
#     project = db.projects.find_one({"_id": ObjectId(project_id)})
#     if not project:
#         return jsonify({"error": "Project not found"}), 404

#     project["_id"] = str(project["_id"])
#     project["team_members"] = [
#         {
#             "_id": str(u["_id"]),
#             "name": u["name"],
#             "email": u["email"],
#             "role": u["role"]
#         }
#         for u in db.users.find({"_id": {"$in": project.get("team_members", [])}})
#     ]
#     return jsonify(project), 200

# 🟡 Get Single Project (only IDs)
@projects_bp.route("/<project_id>", methods=["GET"])
def get_single_project(project_id):
    project = db.projects.find_one({"_id": ObjectId(project_id)})
    if not project:
        return jsonify({"error": "Project not found"}), 404

    project["_id"] = str(project["_id"])
    project["team_members"] = [str(uid) for uid in project.get("team_members", [])]

    return jsonify(project), 200



# # 🟡 Get Single Project
# @projects_bp.route("/<project_id>", methods=["GET"])
# def get_single_project(project_id):
#     project = db.projects.find_one({"_id": ObjectId(project_id)})
#     if not project:
#         return jsonify({"error": "Project not found"}), 404
#     project["_id"] = str(project["_id"])
#     project["team_members"] = [str(uid) for uid in project.get("team_members", [])]
#     return jsonify(project), 200

# # 🟠 Update Project
# @projects_bp.route("/<project_id>", methods=["PUT"])
# def update_project(project_id):
#     data = request.get_json()
#     update_data = {}
#     if "name" in data:
#         update_data["name"] = data["name"]
#     if "repo_url" in data:
#         update_data["repo_url"] = data["repo_url"]
#     if "team_members" in data:
#         update_data["team_members"] = [ObjectId(uid) for uid in data["team_members"]]

#     result = db.projects.update_one({"_id": ObjectId(project_id)}, {"$set": update_data})
#     if result.matched_count == 0:
#         return jsonify({"error": "Project not found"}), 404
#     return jsonify({"message": "Project updated"}), 200

# 🟠 Update Project (with validation)
@projects_bp.route("/<project_id>", methods=["PUT"])
def update_project(project_id):
    data = request.get_json()
    update_data = {}

    if "name" in data:
        update_data["name"] = data["name"]
    if "repo_url" in data:
        update_data["repo_url"] = data["repo_url"]
    if "team_members" in data:
        team_members = [ObjectId(uid) for uid in data["team_members"]]
        existing_users = db.users.count_documents({"_id": {"$in": team_members}})
        if existing_users != len(team_members):
            return jsonify({"error": "One or more team members do not exist"}), 400
        update_data["team_members"] = team_members

    result = db.projects.update_one({"_id": ObjectId(project_id)}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"error": "Project not found"}), 404
    return jsonify({"message": "Project updated"}), 200

# 🔴 Delete Project
@projects_bp.route("/<project_id>", methods=["DELETE"])
def delete_project(project_id):
    result = db.projects.delete_one({"_id": ObjectId(project_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Project not found"}), 404
    return jsonify({"message": "Project deleted"}), 200


# # 🟡 Get All Projects
# @projects_bp.route("", methods=["GET"])
# def get_projects():
#     projects = []
#     for p in db.projects.find():
#         p["_id"] = str(p["_id"])
#         p["team_members"] = [str(uid) for uid in p.get("team_members", [])]
#         projects.append(p)
#     return jsonify(projects), 200