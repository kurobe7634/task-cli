"""引数の解析と画面への表示だけを担当する（design.md 2・5）。"""

import argparse
import sys
import unicodedata

from task_cli import service
from task_cli.storage import TaskError

COLUMN_GAP = 2  # 一覧の列と列の間の空白（design.md 2.2 の出力例より）


def display_width(text: str) -> int:
    """ターミナルでの表示幅を返す。全角文字は2、半角文字は1として数える。"""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def pad(text: str, width: int) -> str:
    """表示幅が width になるように、右側を半角スペースで埋める。"""
    return text + " " * (width - display_width(text))


def format_task_list(tasks: list[dict]) -> str:
    """一覧を design.md 2.2 の形の文字列にする。"""
    if not tasks:
        return "タスクはありません"

    header = ("ID", "ステータス", "タスク名")
    rows = [(str(t["id"]), "完了" if t["done"] else "未完了", t["title"]) for t in tasks]

    # 最後の列以外は、その列で一番広い表示幅 + 列の間の空白 にそろえる
    widths = [
        max(display_width(row[i]) for row in [header, *rows]) + COLUMN_GAP
        for i in range(len(header) - 1)
    ]
    lines = []
    for row in [header, *rows]:
        cells = [pad(cell, w) for cell, w in zip(row, widths)]
        lines.append("".join(cells) + row[-1])
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="task", description="自分ひとりで使うタスク管理CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="タスクを追加する")
    add.add_argument("title", help="タスク名（50文字以内）")

    sub.add_parser("list", help="タスクの一覧を表示する")

    done = sub.add_parser("done", help="タスクを完了にする")
    done.add_argument("id", type=int, help="完了にするタスクのID")

    return parser


def main(argv: list[str] | None = None) -> int:
    """コマンドを実行し、終了コードを返す（design.md 2.4）。"""
    args = build_parser().parse_args(argv)  # 引数の形式が不正なら argparse が終了コード2で終わる

    try:
        if args.command == "add":
            task = service.add(args.title)
            print(f"追加しました: [{task['id']}] {task['title']}")
        elif args.command == "list":
            print(format_task_list(service.list_tasks()))
        elif args.command == "done":
            task, already_done = service.done(args.id)
            if already_done:
                print(f"ID {task['id']} のタスクはすでに完了しています")
            else:
                print(f"完了にしました: [{task['id']}] {task['title']}")
    except TaskError as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
