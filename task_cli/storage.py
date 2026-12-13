"""tasks.json の読み書きだけを担当する（design.md 3・5）。"""

import json
import os
import tempfile
from pathlib import Path

ENV_VAR = "TASK_CLI_FILE"


class TaskError(Exception):
    """利用者に伝えるエラー。メッセージは cli.py がそのまま表示する（design.md 5.1）。"""


def data_path() -> Path:
    """保存ファイルの場所を返す。環境変数があればそれを優先する（design.md 3.1）。"""
    env = os.environ.get(ENV_VAR)
    if env:
        return Path(env)
    return Path.home() / ".task_cli" / "tasks.json"


def load(path: Path | None = None) -> dict:
    """タスクのデータを読む。ファイルがなければ0件として扱う（design.md 3.3）。"""
    path = Path(path) if path is not None else data_path()
    if not path.exists():
        return {"next_id": 1, "tasks": []}
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise TaskError(f"エラー: データファイルを読み込めません（{path}）") from e


def save(data: dict, path: Path | None = None) -> None:
    """タスクのデータを保存する。一時ファイルに書いてから置き換える（design.md 3.3）。"""
    path = Path(path) if path is not None else data_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tasks-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
