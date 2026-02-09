
import sys
import os
import json
import argparse
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Literal

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ==================== MODELS ====================

TaskStatus = Literal['pending', 'done']

class Task:
    def __init__(self, task_id: int, description: str, status: TaskStatus = 'pending',
                 created_at: Optional[str] = None, updated_at: Optional[str] = None):
        self.id = task_id
        self.description = description
        self.status = status
        self.created_at = created_at or datetime.utcnow().isoformat() + 'Z'
        self.updated_at = updated_at

    def to_dict(self) -> Dict:
        return vars(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        return cls(
            task_id=data['id'],
            description=data['description'],
            status=data['status'],
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

class TaskList:
    """Logic Change: Uses a dictionary for O(1) task access by ID"""
    def __init__(self, version: str = '1.0', tasks: Optional[List[Task]] = None):
        self.version = version
        self.registry: Dict[int, Task] = {t.id: t for t in (tasks or [])}

    def get_next_id(self) -> int:
        return max(self.registry.keys() or [0]) + 1

    def to_dict(self) -> Dict:
        return {
            'version': self.version,
            'tasks': [t.to_dict() for t in self.registry.values()]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'TaskList':
        tasks = [Task.from_dict(t) for t in data.get('tasks', [])]
        return cls(version=data.get('version', '1.0'), tasks=tasks)

# ==================== STORAGE SERVICE ====================

class StorageService:
    def __init__(self, data_path: Path):
        self.path = data_path
        self.backup_path = data_path.with_suffix('.backup')

    def load(self) -> TaskList:
        if not self.path.exists():
            return TaskList()
        
        try:
            with self.path.open('r', encoding='utf-8') as f:
                return TaskList.from_dict(json.load(f))
        except (json.JSONDecodeError, KeyError):
            return self._recover_from_backup()

    def _recover_from_backup(self) -> TaskList:
        if self.backup_path.exists():
            with self.backup_path.open('r', encoding='utf-8') as f:
                return TaskList.from_dict(json.load(f))
        return TaskList()

    def save(self, task_list: TaskList):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        
        # Logic: Atomic write via temp file
        if self.path.exists():
            shutil.copy2(self.path, self.backup_path)

        temp_file = self.path.with_suffix(f'.tmp.{os.getpid()}')
        try:
            with temp_file.open('w', encoding='utf-8') as f:
                json.dump(task_list.to_dict(), f, indent=2)
            temp_file.replace(self.path)
        finally:
            if temp_file.exists():
                temp_file.unlink()

# ==================== TASK SERVICE ====================

class TaskService:
    """Logic Change: Service now manipulates the TaskList registry directly"""
    def __init__(self, storage: StorageService):
        self.storage = storage

    def _modify(self, action_func):
        """Internal helper to handle the load-modify-save cycle"""
        task_list = self.storage.load()
        result = action_func(task_list)
        self.storage.save(task_list)
        return result

    def add_task(self, description: str) -> Task:
        def _add(tl: TaskList):
            new_id = tl.get_next_id()
            task = Task(new_id, description.strip())
            tl.registry[new_id] = task
            return task
        return self._modify(_add)

    def list_tasks(self, status_filter: Optional[TaskStatus] = None) -> List[Task]:
        tl = self.storage.load()
        tasks = list(tl.registry.values())
        if status_filter:
            tasks = [t for t in tasks if t.status == status_filter]
        return sorted(tasks, key=lambda x: x.created_at, reverse=True)

    def update_task(self, task_id: int, desc: Optional[str] = None, status: Optional[TaskStatus] = None) -> Task:
        def _update(tl: TaskList):
            if task_id not in tl.registry:
                raise ValueError(f"Task {task_id} not found")
            task = tl.registry[task_id]
            if desc: task.description = desc.strip()
            if status: task.status = status
            task.updated_at = datetime.utcnow().isoformat() + 'Z'
            return task
        return self._modify(_update)

    def delete_task(self, task_id: int):
        def _delete(tl: TaskList):
            if task_id in tl.registry:
                del tl.registry[task_id]
            else:
                raise ValueError(f"Task {task_id} not found")
        self._modify(_delete)

# ==================== UI & UTILS ====================

class UI:
    BLUE = '\033[34m'
    GREEN = '\033[32m'
    RED = '\033[31m'
    RESET = '\033[0m'

    @staticmethod
    def notify(msg: str, type: str = 'info'):
        icons = {'success': (UI.GREEN, '✓'), 'error': (UI.RED, '✗'), 'info': (UI.BLUE, 'ℹ')}
        color, icon = icons.get(type, (UI.RESET, '-'))
        print(f"{color}{icon}{UI.RESET} {msg}")

def get_data_path() -> Path:
    home = Path.home()
    return Path(os.getenv('TODO_DATA_PATH', home / '.todo-app' / 'tasks.json'))

# ==================== INTERACTIVE & MAIN ====================

def interactive_mode(service: TaskService):
    while True:
        print(f"\n{UI.BLUE}--- TO-DO MENU ---{UI.RESET}")
        print("1. Add  2. List  3. Update  4. Delete  5. Exit")
        choice = input("Select: ").strip()

        try:
            if choice == '1':
                desc = input("Description: ")
                t = service.add_task(desc)
                UI.notify(f"Added task {t.id}", 'success')
            elif choice == '2':
                for t in service.list_tasks():
                    stat = '✓' if t.status == 'done' else ' '
                    print(f"[{t.id}] [{stat}] {t.description}")
            elif choice == '4':
                tid = int(input("Task ID to delete: "))
                service.delete_task(tid)
                UI.notify("Deleted", 'success')
            elif choice == '5':
                break
        except Exception as e:
            UI.notify(str(e), 'error')

def main():
    service = TaskService(StorageService(get_data_path()))
    
    parser = argparse.ArgumentParser(description='Refactored Todo CLI')
    subparsers = parser.add_subparsers(dest='cmd')
    
    add_p = subparsers.add_parser('add')
    add_p.add_argument('desc')
    
    list_p = subparsers.add_parser('list')
    list_p.add_argument('--status', choices=['pending', 'done'])

    args = parser.parse_args()

    if not args.cmd:
        interactive_mode(service)
    elif args.cmd == 'add':
        service.add_task(args.desc)
        UI.notify("Task added", 'success')
    elif args.cmd == 'list':
        tasks = service.list_tasks(args.status)
        for t in tasks:
            print(f"{t.id}: {t.description} ({t.status})")

if __name__ == '__main__':
    main()
