from flask import Blueprint, request, jsonify, render_template
from werkzeug.security import generate_password_hash

from backoffice.auth import admin_required, admin_page_required
from database.models.branch import Branch
from database.models.user import User

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

MIN_PASSWORD_LENGTH = 8
MAX_USERNAME_LENGTH = 50


def _parse_branch_id(raw):
    """Return (is_valid, branch_id). None means 'unassigned'."""
    if raw is None:
        return True, None
    if isinstance(raw, int) and not isinstance(raw, bool):
        return True, raw
    return False, None


# Admin page
@admin_bp.route("/page")
@admin_page_required
def admin_page(db, current_user):
    return render_template("admin.html")


# List all users (including deactivated ones)
@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users(db, current_user):
    users = db.query(User).order_by(User.id).all()

    return jsonify([
        {
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "branch_id": user.branch_id,
            "branch": user.branch.name if user.branch else "Unassigned",
            "is_deleted": bool(user.is_deleted)
        }
        for user in users
    ])


# List branches
@admin_bp.route("/branches", methods=["GET"])
@admin_required
def list_branches(db, current_user):
    branches = db.query(Branch).order_by(Branch.name).all()

    return jsonify([
        {"id": branch.id, "name": branch.name}
        for branch in branches
    ])


# Create common user
@admin_bp.route("/users", methods=["POST"])
@admin_required
def create_user(db, current_user):
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if (not isinstance(username, str) or not isinstance(password, str)
            or not username.strip() or not password):
        return jsonify({"error": "Username and password are required"}), 400

    username = username.strip()

    if len(username) > MAX_USERNAME_LENGTH:
        return jsonify({
            "error": f"Username must be at most {MAX_USERNAME_LENGTH} characters"
        }), 400

    if len(password) < MIN_PASSWORD_LENGTH:
        return jsonify({
            "error": f"Password must be at least {MIN_PASSWORD_LENGTH} characters"
        }), 400

    valid, branch_id = _parse_branch_id(data.get("branch_id"))
    if not valid:
        return jsonify({"error": "Invalid branch"}), 400

    # Deactivated users keep their username, so it stays reserved.
    if db.query(User).filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 409

    if branch_id is not None:
        if not db.query(Branch).filter_by(id=branch_id).first():
            return jsonify({"error": "Branch not found"}), 404

    new_user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="user",
        branch_id=branch_id,
        is_deleted=False
    )

    try:
        db.add(new_user)
        db.commit()
        return jsonify({"message": "User created successfully"}), 201
    except Exception:
        db.rollback()
        return jsonify({"error": "Could not create user"}), 500


# Change a common user's branch
@admin_bp.route("/users/<int:user_id>/branch", methods=["PUT"])
@admin_required
def change_branch(db, current_user, user_id):
    data = request.get_json(silent=True) or {}

    valid, branch_id = _parse_branch_id(data.get("branch_id"))
    if not valid:
        return jsonify({"error": "Invalid branch"}), 400

    user = db.query(User).filter_by(id=user_id, role="user").first()

    if not user:
        return jsonify({"error": "Common user not found"}), 404

    if user.is_deleted:
        return jsonify({"error": "Cannot edit a deactivated user"}), 400

    if branch_id is not None:
        if not db.query(Branch).filter_by(id=branch_id).first():
            return jsonify({"error": "Branch not found"}), 404

    user.branch_id = branch_id

    try:
        db.commit()
        return jsonify({"message": "Branch updated successfully"})
    except Exception:
        db.rollback()
        return jsonify({"error": "Could not update branch"}), 500


# Change a common user's password
@admin_bp.route("/users/<int:user_id>/password", methods=["PUT"])
@admin_required
def change_password(db, current_user, user_id):
    data = request.get_json(silent=True) or {}
    password = data.get("password")

    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        return jsonify({
            "error": f"Password must be at least {MIN_PASSWORD_LENGTH} characters"
        }), 400

    user = db.query(User).filter_by(
        id=user_id,
        role="user",
        is_deleted=False
    ).first()

    if not user:
        return jsonify({"error": "Active common user not found"}), 404

    user.password_hash = generate_password_hash(password)

    try:
        db.commit()
        return jsonify({"message": "Password updated successfully"})
    except Exception:
        db.rollback()
        return jsonify({"error": "Could not update password"}), 500


# Soft-delete a common user (stock records are never touched)
@admin_bp.route("/users/<int:user_id>", methods=["DELETE"])
@admin_required
def delete_user(db, current_user, user_id):
    user = db.query(User).filter_by(id=user_id, role="user").first()

    if not user:
        return jsonify({"error": "Common user not found"}), 404

    if user.is_deleted:
        return jsonify({"error": "User is already deactivated"}), 400

    user.is_deleted = True

    try:
        db.commit()
        return jsonify({"message": "User deactivated successfully"})
    except Exception:
        db.rollback()
        return jsonify({"error": "Could not deactivate user"}), 500
