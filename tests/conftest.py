"""テスト共通の設定。"""

import pytest


@pytest.fixture(autouse=True)
def data_file(tmp_path, monkeypatch):
    """すべてのテストで一時ファイルを使い、本物のデータを触らないようにする（design.md 3.1）。"""
    path = tmp_path / "tasks.json"
    monkeypatch.setenv("TASK_CLI_FILE", str(path))
    return path
