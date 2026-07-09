from flask import Blueprint, request, jsonify
from pydantic import ValidationError
from datetime import date, datetime
from ..classes import CreateTaskDTO, UpdateTaskDTO
from ..src.db_handlers import task_repository
from pandas import NaT

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

@tasks_bp.route('', methods=['GET'])
def list_tasks():
    print('[API] GET /api/tasks - list all tasks')
    tasks = task_repository.get_all_tasks()
    print(f'[API] /api/tasks - returned {len(tasks)} tasks')
    return jsonify(tasks)

@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task_by_id(task_id):
    print(f'[API] GET /api/tasks/{task_id}')
    task = task_repository.get_task_by_id(task_id)
    print(f'[API] /api/tasks/{task_id} - {task}')
    return jsonify(task)

@tasks_bp.route('/between', methods=['GET'])
def list_tasks_bw():
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    print(f'[API] GET /api/tasks/between?date_from={date_from}&date_to={date_to}')
    if not date_from or not date_to:
        return jsonify({"error": "Missing date_from or date_to"}), 400
    tasks = task_repository.get_all_tasks_between_dates(date_from, date_to)
    print(f'[API] /api/tasks/between - returned {len(tasks)} tasks')
    return jsonify(tasks)

@tasks_bp.route('', methods=['POST'])
def create_task():
    data = request.get_json()
    print(f'[API] POST /api/tasks - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        task_dto = CreateTaskDTO(**data)
    except ValidationError as e:
        print(f'[API] POST /api/tasks - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    if task_dto.due_date:
        try:
            task_dto.due_date = date.fromisoformat(task_dto.due_date).isoformat()
        except ValueError:
            return jsonify({"error": "Invalid due_date format, use YYYY-MM-DD"}), 400
    task_repository.insert_task(task_dto)
    print(f'[API] POST /api/tasks - task created successfully')
    return jsonify({"status": 'success'})

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    print(f'[API] PUT /api/tasks/{task_id} - data: {data}')
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    try:
        upd_task_dto = UpdateTaskDTO(**data, task_id=task_id)
    except ValidationError as e:
        print(f'[API] PUT /api/tasks/{task_id} - validation error: {e.errors()}')
        return jsonify(e.errors()), 400
    if upd_task_dto.due_date:
        try:
            upd_task_dto.due_date = date.fromisoformat(upd_task_dto.due_date).isoformat()
        except ValueError:
            return jsonify({"error": "Invalid due_date format, use YYYY-MM-DD"}), 400
    if upd_task_dto.closed_dttm is not None:
        upd_task_dto.task_status = 2
    if upd_task_dto.task_status is not None:
        if upd_task_dto.task_status == 1:
            upd_task_dto.closed_dttm = None
            print(f'[API] PUT /api/tasks/{task_id} - status changed to 1 (active), closed_dttm set to None')
        elif upd_task_dto.task_status == 2:
            task_from_db = task_repository.get_task_by_id(task_id)
            assert task_from_db is not None, f'task must be saved in database before updating'
            is_closed_dttm_null = task_from_db.closed_dttm is None or task_from_db.closed_dttm is NaT
            if is_closed_dttm_null:
                upd_task_dto.closed_dttm = datetime.now()
                print(f'[API] PUT /api/tasks/{task_id} - status changed to 2 (completed), closed_dttm set to {datetime.now()}')
            else:
                print(f'[API] PUT /api/tasks/{task_id} - status changed to 2 (completed), closed_dttm already exists: {task_from_db.closed_dttm}')
    task_repository.update_task(upd_task_dto)
    print(f'[API] PUT /api/tasks/{task_id} - task updated successfully')
    return jsonify({"status": 'success'})

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    print(f'[API] DELETE /api/tasks/{task_id}')
    if task_repository.delete_task(task_id):
        print(f'[API] DELETE /api/tasks/{task_id} - deleted')
        return jsonify({"status": "deleted"})
    else:
        print(f'[API] DELETE /api/tasks/{task_id} - not deleted')
        return jsonify({'status': 'not deleted'})