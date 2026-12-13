"""T2: storage.py のテスト（tasks.md T2 の完了条件に対応）"""

from pathlib import Path

import pytest

from task_cli import storage
from task_cli.storage import TaskError


def sample_data():
    return {
        "next_id": 3,
        "tasks": [
            {"id": 1, "title": "買い物", "done": True},
            {"id": 2, "title": "掃除", "done": False},
        ],
    }


def test_ファイルがないとき0件でnext_idが1として読める(tmp_path):
    path = tmp_path / "tasks.json"

    data = storage.load(path)

    assert data == {"next_id": 1, "tasks": []}


def test_保存したものを読み直すと同じ内容になる(tmp_path):
    path = tmp_path / "tasks.json"

    storage.save(sample_data(), path)

    assert storage.load(path) == sample_data()


def test_日本語がそのまま保存される(tmp_path):
    path = tmp_path / "tasks.json"

    storage.save(sample_data(), path)

    text = path.read_text(encoding="utf-8")
    assert "買い物" in text
    assert "\\u" not in text


def test_保存先のフォルダがなくても作って保存できる(tmp_path):
    path = tmp_path / "なし" / "さらになし" / "tasks.json"

    storage.save(sample_data(), path)

    assert path.exists()


def test_壊れたファイルを読むとTaskErrorになりファイルは変更されない(tmp_path):
    path = tmp_path / "tasks.json"
    broken = '{"next_id": 1, "tasks": ['
    path.write_text(broken, encoding="utf-8")

    with pytest.raises(TaskError) as excinfo:
        storage.load(path)

    assert "データファイルを読み込めません" in str(excinfo.value)
    assert str(path) in str(excinfo.value)
    assert path.read_text(encoding="utf-8") == broken


def test_環境変数TASK_CLI_FILEがあればそのパスが使われる(tmp_path, monkeypatch):
    path = tmp_path / "env.json"
    monkeypatch.setenv("TASK_CLI_FILE", str(path))

    storage.save(sample_data())

    assert path.exists()
    assert storage.load() == sample_data()


def test_環境変数がなければ既定の場所が使われる(monkeypatch):
    monkeypatch.delenv("TASK_CLI_FILE", raising=False)

    assert storage.data_path() == Path.home() / ".task_cli" / "tasks.json"


def test_保存後に一時ファイルが残らない(tmp_path):
    path = tmp_path / "tasks.json"

    storage.save(sample_data(), path)

    assert [p.name for p in tmp_path.iterdir()] == ["tasks.json"]
