"""service.py のテスト（tasks.md T3〜T5 の完了条件に対応）"""

import pytest

from task_cli import service, storage
from task_cli.storage import TaskError


# ---- T3. タスクの追加 ----

def test_追加したタスクが未完了として保存される():
    service.add("買い物")

    data = storage.load()
    assert data["tasks"] == [{"id": 1, "title": "買い物", "done": False}]


def test_追加したタスクが戻り値で返る():
    task = service.add("買い物")

    assert task == {"id": 1, "title": "買い物", "done": False}


def test_IDは追加のたびに1ずつ増える():
    first = service.add("買い物")
    second = service.add("掃除")

    assert (first["id"], second["id"]) == (1, 2)
    assert storage.load()["next_id"] == 3


def test_IDはnext_idから振られる():
    storage.save({"next_id": 5, "tasks": []})

    task = service.add("買い物")

    assert task["id"] == 5
    assert storage.load()["next_id"] == 6


@pytest.mark.parametrize("title", ["", " ", "　", " \t "])
def test_空や空白だけのタスク名はTaskErrorになり保存されない(title, data_file):
    with pytest.raises(TaskError) as excinfo:
        service.add(title)

    assert str(excinfo.value) == "エラー: タスク名を入力してください"
    assert not data_file.exists()


def test_前後の空白は取り除かれて保存される():
    task = service.add("  買い物　")

    assert task["title"] == "買い物"
    assert storage.load()["tasks"][0]["title"] == "買い物"


def test_50文字のタスク名は追加できる():
    title = "あ" * 50

    task = service.add(title)

    assert task["title"] == title


def test_51文字のタスク名はTaskErrorになり保存されない(data_file):
    with pytest.raises(TaskError) as excinfo:
        service.add("あ" * 51)

    assert str(excinfo.value) == "エラー: タスク名は50文字以内で入力してください"
    assert not data_file.exists()


def test_前後の空白を除いて50文字なら追加できる():
    task = service.add(" " + "あ" * 50 + " ")

    assert task["title"] == "あ" * 50


# ---- T4. タスクの一覧 ----

def test_完了と未完了のどちらのタスクも返る():
    storage.save({
        "next_id": 3,
        "tasks": [
            {"id": 1, "title": "買い物", "done": True},
            {"id": 2, "title": "掃除", "done": False},
        ],
    })

    tasks = service.list_tasks()

    assert [(t["id"], t["done"]) for t in tasks] == [(1, True), (2, False)]


def test_IDの小さい順に並んで返る():
    storage.save({
        "next_id": 4,
        "tasks": [
            {"id": 3, "title": "洗濯", "done": False},
            {"id": 1, "title": "買い物", "done": False},
            {"id": 2, "title": "掃除", "done": True},
        ],
    })

    tasks = service.list_tasks()

    assert [t["id"] for t in tasks] == [1, 2, 3]


def test_追加した順に並んで返る():
    service.add("買い物")
    service.add("掃除")
    service.add("洗濯")

    assert [t["title"] for t in service.list_tasks()] == ["買い物", "掃除", "洗濯"]


def test_タスクがないときは空の一覧が返る():
    assert service.list_tasks() == []


# ---- T5. タスクの完了 ----

def test_指定したIDのタスクが完了になり保存される():
    service.add("買い物")
    service.add("掃除")

    task, already_done = service.done(1)

    assert task == {"id": 1, "title": "買い物", "done": True}
    assert already_done is False
    assert [t["done"] for t in storage.load()["tasks"]] == [True, False]


def test_存在しないIDはTaskErrorになり何も変わらない(data_file):
    service.add("買い物")
    before = data_file.read_text(encoding="utf-8")

    with pytest.raises(TaskError) as excinfo:
        service.done(9)

    assert str(excinfo.value) == "エラー: ID 9 のタスクは存在しません"
    assert data_file.read_text(encoding="utf-8") == before


def test_タスクが1件もないときに完了するとTaskErrorになる(data_file):
    with pytest.raises(TaskError):
        service.done(1)

    assert not data_file.exists()


def test_すでに完了のタスクはそのことが戻り値でわかり何も変わらない(data_file):
    service.add("買い物")
    service.done(1)
    before = data_file.read_text(encoding="utf-8")

    task, already_done = service.done(1)

    assert task == {"id": 1, "title": "買い物", "done": True}
    assert already_done is True
    assert data_file.read_text(encoding="utf-8") == before


# ---- T7. 受け入れ確認で見つかった不足分 ----

def test_半角50文字のタスク名は追加できる():
    assert service.add("a" * 50)["title"] == "a" * 50


def test_半角51文字のタスク名はTaskErrorになる():
    with pytest.raises(TaskError):
        service.add("a" * 51)


def test_全角と半角が混ざっても1文字ずつ数える():
    assert service.add("あa" * 25)["title"] == "あa" * 25
    with pytest.raises(TaskError):
        service.add("あa" * 25 + "x")
