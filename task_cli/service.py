"""タスクの追加・一覧・完了の処理と入力チェックを担当する（design.md 5）。

画面への表示とファイル操作はしない。ファイル操作は storage.py に任せる。
"""

from task_cli import storage
from task_cli.storage import TaskError

MAX_TITLE_LENGTH = 50


def add(title: str) -> dict:
    """タスクを未完了として追加し、追加したタスクを返す（R1、design.md 2.1・3.2・4）。"""
    title = title.strip()
    if not title:
        raise TaskError("エラー: タスク名を入力してください")
    if len(title) > MAX_TITLE_LENGTH:
        raise TaskError(f"エラー: タスク名は{MAX_TITLE_LENGTH}文字以内で入力してください")

    data = storage.load()
    task = {"id": data["next_id"], "title": title, "done": False}
    data["tasks"].append(task)
    data["next_id"] += 1
    storage.save(data)
    return task


def list_tasks() -> list[dict]:
    """すべてのタスクを ID の小さい順に返す。完了済みも含む（R2、design.md 2.2）。"""
    data = storage.load()
    return sorted(data["tasks"], key=lambda task: task["id"])


def done(task_id: int) -> tuple[dict, bool]:
    """指定した ID のタスクを完了にする（R3、design.md 2.3・5.1）。

    戻り値は (タスク, すでに完了だったか)。すでに完了だった場合は保存しない。
    """
    data = storage.load()
    for task in data["tasks"]:
        if task["id"] == task_id:
            if task["done"]:
                return task, True
            task["done"] = True
            storage.save(data)
            return task, False
    raise TaskError(f"エラー: ID {task_id} のタスクは存在しません")
