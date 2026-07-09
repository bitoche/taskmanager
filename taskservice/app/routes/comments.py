from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from ..classes import CreateTaskCommentDTO, UpdateTaskCommentDTO
from ..src.db_handlers import task_comment_repository

comments_bp = Blueprint('comments', __name__, url_prefix='/api/tasks')

@comments_bp.route('/comment', methods=['POST'])
def create_comment_to_task():
    data = request.get_json()
    print(f'[API] POST /api/tasks/comment - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        create_comm_dto = CreateTaskCommentDTO(**data)
    except ValidationError as e:
        print(f'[API] POST /api/tasks/comment - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_comment_repository.insert_task_comment(create_comm_dto)
    print(f'[API] POST /api/tasks/comment - comment created for task_id={data.get("task_id")}')
    return jsonify({'status': 'success'})

@comments_bp.route('/<int:task_id>/comments', methods=['GET'])
def get_task_comments(task_id):
    print(f'[API] GET /api/tasks/{task_id}/comments')
    comments = task_comment_repository.get_task_comments_by_task_id(task_id)
    print(f'[API] /api/tasks/{task_id}/comments - returned {len(comments)} comments')
    return jsonify(comments)

@comments_bp.route('/comment/delete/<int:comment_id>', methods=['DELETE'])
def delete_task_comment(comment_id):
    print(f'[API] DELETE /api/tasks/comment/delete/{comment_id}')
    task_comment_repository.delete_task_comment(comment_id)
    print(f'[API] /api/tasks/comment/delete/{comment_id} - deleted')
    return jsonify({'status': 'success'})

@comments_bp.route('/comment/<int:comment_id>', methods=['PUT'])
def update_task_comment(comment_id):
    data = request.get_json()
    print(f'[API] PUT /api/tasks/comment/{comment_id} - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        upd_task_comment_dto = UpdateTaskCommentDTO(**data, comment_id=comment_id)
    except ValidationError as e:
        print(f'[API] PUT /api/tasks/comment/{comment_id} - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_comment_repository.update_task_comment(upd_task_comment_dto)
    print(f'[API] /api/tasks/comment/{comment_id} - updated')
    return jsonify({"status": 'success'})