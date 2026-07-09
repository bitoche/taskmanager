from flask import Blueprint, jsonify
from ..src import remote_files_handler

remote_bp = Blueprint('remote', __name__, url_prefix='/api/remote_db')

@remote_bp.route('/sync_download', methods=['GET'])
def download_updated_tasks_db():
    print('[API] POST /api/remote_db/sync_download')
    remote_api = remote_files_handler.get_remote_files_handler()
    res = remote_api.download_file()
    print(f'[API] /api/remote_db/sync_download - result: {res}')
    return jsonify({'status': res})

@remote_bp.route('/sync_upload', methods=['GET'])
def upload_updated_tasks_db():
    print('[API] POST /api/remote_db/sync_upload')
    remote_api = remote_files_handler.get_remote_files_handler()
    res = remote_api.upload_file()
    print(f'[API] /api/remote_db/sync_upload - result: {res}')
    return jsonify({'status': res})

@remote_bp.route('/check_updates', methods=['GET'])
def check_remote_db_for_updates():
    print('[API] GET /api/remote_db/check_updates')
    remote_api = remote_files_handler.get_remote_files_handler()
    hash_equals = remote_api.is_remote_equals_local_file()
    res = False
    if not hash_equals:
        compare_res = remote_api.compare_file_versions()
        print(f'[API] /api/remote_db/check_updates - versions differ, compare result: {compare_res}')
        if compare_res == 'remote_newer':
            res = True
        elif compare_res == 'error':
            res = None
    else:
        print('[API] /api/remote_db/check_updates - versions equal, no updates')
    print(f'[API] /api/remote_db/check_updates - response: {res}')
    return jsonify({'updates': res})