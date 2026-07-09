from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from ..classes import CreatePriorityDTO, UpdatePriorityDTO, TaskPriority
from ..src.db_handlers import task_priority_repository

priority_bp = Blueprint('priority', __name__, url_prefix='/api/priority')


@priority_bp.route('', methods=['POST'])
def create_new_priority():
    data = request.get_json()
    print(f'[API] POST /api/priority - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        create_priority_dto = CreatePriorityDTO(**data)
    except ValidationError as e:
        print(f'[API] POST /api/priority - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_priority_repository.insert_priority(create_priority_dto)
    print(f'[API] POST /api/priority - priority created: {data.get("name")}')
    return jsonify({'status': 'success'})


@priority_bp.route('/<int:priority_id>', methods=['GET'])
def get_priority_by_id(priority_id):
    print(f'[API] GET /api/priority/{priority_id}')
    priority = task_priority_repository.get_priority_by_id(priority_id)
    print(f'[API] /api/priority/{priority_id} - {priority}')
    return jsonify(priority)

@priority_bp.route('', methods=['GET'])
def get_all_priority():
    print(f'[API] GET /api/priority')
    priority = task_priority_repository.get_all_priorities()
    print(f'[API] /api/priority - {priority}')
    return jsonify(priority)


@priority_bp.route('/<int:priority_id>', methods=['DELETE'])
def delete_task_tag_global(priority_id):
    print(f'[API] DELETE /api/priority/{priority_id}')
    task_priority_repository.delete_priority_by_id(priority_id)
    print(f'[API] DELETE /api/priority/{priority_id} - deleted')
    return jsonify({'status': 'success'})


@priority_bp.route('/<int:priority_id>', methods=['PUT'])
def update_priority(priority_id):
    data = request.get_json()
    print(f'[API] PUT /api/priority/{priority_id} - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        upd_dto = UpdatePriorityDTO(**data)
    except ValidationError as e:
        print(f'[API] PUT /api/priority/{priority_id} - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    task_priority_repository.update_priority(upd_dto)
    print(f'[API] PUT /api/priority/{priority_id} - updated')
    return jsonify({"status": 'success'})
