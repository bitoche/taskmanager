from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from ..classes import CreateTaskTagDTO, CreateTaskTagXTaskDTO, UpdateTaskTagDTO
from ..src.db_handlers import task_tag_repository

tags_bp = Blueprint('tags', __name__, url_prefix='/api')


@tags_bp.route('/task_tags', methods=['POST'])
def create_new_task_tag():
    data = request.get_json()
    print(f'[API] POST /api/task_tags - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        create_tag_dto = CreateTaskTagDTO(**data)
    except ValidationError as e:
        print(f'[API] POST /api/task_tags - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_tag_repository.create_new_task_tag(create_tag_dto)
    print(f'[API] POST /api/task_tags - tag created: {data.get("tag_text")}')
    return jsonify({'status': 'success'})


@tags_bp.route('/task_tags/assign', methods=['POST'])
def assign_tag_to_task():
    data = request.get_json()
    print(f'[API] POST /api/task_tags/assign - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        create_ttgxt_dto = CreateTaskTagXTaskDTO(**data)
    except ValidationError as e:
        print(f'[API] POST /api/task_tags/assign - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_tag_repository.create_new_task_tag_x_task(create_ttgxt_dto)
    print(f'[API] POST /api/task_tags/assign - tag {data.get("task_tag_id")} assigned to task {data.get("task_id")}')
    return jsonify({'status': 'success'})


@tags_bp.route('/task_tags/unassign/<int:task_tag_id>/task/<int:task_id>', methods=['DELETE'])
def unassign_tag_from_task(task_tag_id, task_id):
    print(f'[API] DELETE /api/task_tags/unassign/{task_tag_id}/task/{task_id}')
    task_tag_repository.delete_task_tag_x_task(task_tag_id=task_tag_id, task_id=task_id)
    print(f'[API] DELETE /api/task_tags/unassign/{task_tag_id}/task/{task_id} - unassigned')
    return jsonify({'status': 'success'})


@tags_bp.route('/task_tags', methods=['GET'])
def get_all_task_tags():
    print('[API] GET /api/task_tags')
    tags = task_tag_repository.get_all_task_tags()
    print(f'[API] GET /api/task_tags - returned {len(tags)} tags')
    return jsonify(tags)


@tags_bp.route('/task_tags/tasks', methods=['GET'])
def get_all_tags_with_tasks():
    print('[API] GET /api/task_tags/tasks')
    ttgxt = task_tag_repository.get_all_task_tag_x_task_entries()
    print(f'[API] GET /api/task_tags/tasks - returned {len(ttgxt)} assignments')
    return jsonify(ttgxt)


@tags_bp.route('/task_tags/<int:task_tag_id>', methods=['DELETE'])
def delete_task_tag_global(task_tag_id):
    print(f'[API] DELETE /api/task_tags/{task_tag_id}')
    task_tag_repository.delete_task_tag(task_tag_id)
    print(f'[API] DELETE /api/task_tags/{task_tag_id} - deleted')
    return jsonify({'status': 'success'})


@tags_bp.route('/task_tags/<int:task_tag_id>', methods=['PUT'])
def update_task_tag(task_tag_id):
    data = request.get_json()
    print(f'[API] PUT /api/task_tags/{task_tag_id} - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        upd_task_tag_dto = UpdateTaskTagDTO(**data, task_tag_id=task_tag_id)
    except ValidationError as e:
        print(f'[API] PUT /api/task_tags/{task_tag_id} - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_tag_repository.update_task_tag(upd_task_tag_dto)
    print(f'[API] PUT /api/task_tags/{task_tag_id} - updated')
    return jsonify({"status": 'success'})
