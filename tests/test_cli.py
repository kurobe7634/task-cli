"""T6: cli.py のテスト（tasks.md T6 の完了条件に対応）

conftest.py により、環境変数 TASK_CLI_FILE は一時ファイルを指している。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from task_cli import cli


def run(capsys, *args):
    """cli.main を実行し、(終了コード, 標準出力, 標準エラー出力) を返す。"""
    try:
        code = cli.main(list(args))
    except SystemExit as e:  # argparse が引数エラーで終了する場合
        code = e.code
    out, err = capsys.readouterr()
    return code, out, err


# ---- add（design 2.1）----

def test_addの出力例と一致する(capsys):
    code, out, err = run(capsys, "add", "買い物")

    assert (code, out, err) == (0, "追加しました: [1] 買い物\n", "")


def test_addで空のタスク名はエラー(capsys):
    code, out, err = run(capsys, "add", "")

    assert (code, out, err) == (1, "", "エラー: タスク名を入力してください\n")


def test_addで51文字はエラー(capsys):
    code, out, err = run(capsys, "add", "あ" * 51)

    assert (code, out, err) == (1, "", "エラー: タスク名は50文字以内で入力してください\n")


# ---- list（design 2.2）----

def test_listの出力例と一致する(capsys):
    run(capsys, "add", "買い物")
    run(capsys, "add", "掃除")
    run(capsys, "done", "1")

    code, out, err = run(capsys, "list")

    assert code == 0
    assert err == ""
    assert out == (
        "ID  ステータス  タスク名\n"
        "1   完了        買い物\n"
        "2   未完了      掃除\n"
    )


def test_listでタスクがないとき(capsys):
    code, out, err = run(capsys, "list")

    assert (code, out, err) == (0, "タスクはありません\n", "")


def test_listでIDの桁が増えても列がそろう(capsys):
    from task_cli import storage
    storage.save({
        "next_id": 1001,
        "tasks": [
            {"id": 9, "title": "買い物", "done": False},
            {"id": 1000, "title": "掃除", "done": True},
        ],
    })

    code, out, _ = run(capsys, "list")

    assert out == (
        "ID    ステータス  タスク名\n"
        "9     未完了      買い物\n"
        "1000  完了        掃除\n"
    )


# ---- done（design 2.3）----

def test_doneの出力例と一致する(capsys):
    run(capsys, "add", "買い物")

    code, out, err = run(capsys, "done", "1")

    assert (code, out, err) == (0, "完了にしました: [1] 買い物\n", "")


def test_doneで存在しないIDはエラー(capsys):
    code, out, err = run(capsys, "done", "9")

    assert (code, out, err) == (1, "", "エラー: ID 9 のタスクは存在しません\n")


def test_doneですでに完了のときはエラーにしない(capsys):
    run(capsys, "add", "買い物")
    run(capsys, "done", "1")

    code, out, err = run(capsys, "done", "1")

    assert (code, out, err) == (0, "ID 1 のタスクはすでに完了しています\n", "")


def test_doneでIDが数字でないと終了コード2(capsys):
    code, out, err = run(capsys, "done", "abc")

    assert code == 2
    assert out == ""
    assert err != ""


# ---- データファイルのエラー（design 3.3）----

def test_データファイルが壊れているとエラー(capsys, data_file):
    data_file.write_text("{壊れている", encoding="utf-8")

    code, out, err = run(capsys, "list")

    assert code == 1
    assert out == ""
    assert err == f"エラー: データファイルを読み込めません（{data_file}）\n"


# ---- 起動方法（design 5.2）----

def test_taskコマンドとして起動できる(data_file):
    command = Path(sys.executable).parent / "task"
    if not command.exists():
        pytest.skip("task コマンドがインストールされていない")

    env = {**os.environ, "TASK_CLI_FILE": str(data_file)}
    result = subprocess.run(
        [str(command), "add", "買い物"], capture_output=True, text=True, env=env
    )

    assert result.returncode == 0
    assert result.stdout == "追加しました: [1] 買い物\n"


# ---- T7. 受け入れ確認で見つかった不足分 ----

def test_別々に起動してもタスクが残っている(data_file):
    """非機能要件「ツールを終了して再度起動しても、登録したタスクが残っている」"""
    command = Path(sys.executable).parent / "task"
    if not command.exists():
        pytest.skip("task コマンドがインストールされていない")
    env = {**os.environ, "TASK_CLI_FILE": str(data_file)}

    def task(*args):
        return subprocess.run([str(command), *args], capture_output=True, text=True, env=env)

    task("add", "買い物")
    task("add", "掃除")
    task("done", "1")
    result = task("list")  # ここまでとは別のプロセスとして起動している

    assert result.stdout == (
        "ID  ステータス  タスク名\n"
        "1   完了        買い物\n"
        "2   未完了      掃除\n"
    )
