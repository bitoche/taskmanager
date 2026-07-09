import pandas as pd
from ...classes import TaskPriority, CreatePriorityDTO, UpdatePriorityDTO, _df_to_list_of_obj
from ...models import get_db

def get_all_priorities() -> list[TaskPriority]:
    print('get all priorities')
    with get_db() as conn:
        df = conn.sql(f"""
            SELECT t.* 
            FROM "task_priority" t
            ORDER BY priority_sorting_weight ASC;
        """).df()
        print(df)
    return _df_to_list_of_obj(df, TaskPriority)


def get_priority_by_id(priority_id: int) -> TaskPriority | None:
    print(f'get priority by id {priority_id}')
    assert priority_id is not None
    with get_db() as conn:
        df = conn.sql(f'SELECT * FROM "task_priority" where priority_id = {priority_id};').df()
    if len(df) > 0:
        assert len(df) < 2, f'internal storage error: there is {len(df)} priorities by one priority_id ({priority_id})'
        return _df_to_list_of_obj(df, TaskPriority)[0]
    else:
        return None

def delete_priority_by_id(priority_id: int) -> bool:
    print(f'delete priority by id {priority_id}')
    try:
        with get_db() as conn:
            conn.sql(f'DELETE FROM "task_priority" WHERE priority_id = {priority_id};')
            conn.sql(f'UPDATE "tasks" SET task_priority_id = NULL WHERE task_priority_id = {priority_id};')
        return True
    except Exception as e:
        print(e)
        return False

def update_priority(dto: UpdatePriorityDTO):
    print(f'update priority by id {dto.priority_id}')
    # собираем все поля кроме task_id и приватных
    all_fields = {
        k: v
        for k, v
        in vars(dto).items()
        if not k.startswith('_')
           and not callable(k)
           and k != 'priority_id'
    }
    # фильтруем None значения, кроме closed_dttm - его можно обнулять
    priority_d = {
        k: v
        for k, v in all_fields.items()
        if v is not None
    }
    assert len(priority_d) > 0, f'update must contain at least one attr: {dto}'
    with get_db() as conn:
        sets = []
        for k, v in priority_d.items():
            if v is None:
                sets.append(f'"{k}" = NULL')
            else:
                sets.append(f'"{k}" = \'{v}\'')
        res = conn.sql(f"""
                UPDATE "task_priority"
                SET {', '.join(sets)}
                WHERE priority_id = {dto.priority_id};""")
    return res

def insert_priority(dto: CreatePriorityDTO):
    print(f'insert priority {dto}')
    new_priority= TaskPriority(**dto.__dict__)
    new_priority_d = {
        k: v
        for k, v
        in vars(new_priority).items()
        if not k.startswith('_')
           and not callable(k)
           and v is not None
    }
    with get_db() as conn:
        res = conn.sql(f"""
                INSERT INTO "task_priority" ({', '.join([f'"{k}"' for k in new_priority_d])}) VALUES
                ({', '.join([f"'{v}'" for v in new_priority_d.values()])});""")
    return res