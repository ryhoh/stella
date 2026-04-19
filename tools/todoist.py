#!/usr/bin/env python3
"""
Todoist CLI - シンプルなTodoistタスク管理スクリプト

使い方:
  python3 tools/todoist.py list              # 全タスク一覧
  python3 tools/todoist.py list today        # 今日のタスク
  python3 tools/todoist.py add "タスク名"    # タスク追加
  python3 tools/todoist.py done <task_id>    # タスクを完了にする
"""

import os
import sys
import json
from datetime import date

import requests
from dotenv import load_dotenv

# .env からトークンを読み込む
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

API_TOKEN = os.getenv("TODOIST_API_TOKEN")
BASE_URL = "https://api.todoist.com/api/v1"


def get_headers():
    if not API_TOKEN:
        print("エラー: TODOIST_API_TOKEN が設定されていません (.env を確認してください)")
        sys.exit(1)
    return {"Authorization": f"Bearer {API_TOKEN}"}


def list_tasks(filter_today=False):
    params = {}
    if filter_today:
        params["filter"] = "today"

    res = requests.get(f"{BASE_URL}/tasks", headers=get_headers(), params=params)
    res.raise_for_status()
    data = res.json()

    # v1 API はページネーション形式 {"results": [...]} の場合がある
    if isinstance(data, dict):
        tasks = data.get("results", [])
    else:
        tasks = data

    if not tasks:
        print("タスクはありません。")
        return

    for task in tasks:
        due = task.get("due")
        if isinstance(due, dict):
            due_str = f" [{due.get('date', '')}]"
        elif isinstance(due, str):
            due_str = f" [{due}]"
        else:
            due_str = ""
        print(f"[{task['id']}] {task['content']}{due_str}")


def add_task(content):
    payload = {"content": content}
    res = requests.post(f"{BASE_URL}/tasks", headers=get_headers(), json=payload)
    res.raise_for_status()
    task = res.json()
    print(f"追加しました: [{task['id']}] {task['content']}")


def complete_task(task_id):
    res = requests.post(f"{BASE_URL}/tasks/{task_id}/close", headers=get_headers())
    res.raise_for_status()
    print(f"完了にしました: {task_id}")


def main():
    args = sys.argv[1:]

    if not args:
        print(__doc__)
        sys.exit(0)

    cmd = args[0]

    if cmd == "list":
        filter_today = len(args) > 1 and args[1] == "today"
        list_tasks(filter_today)

    elif cmd == "add":
        if len(args) < 2:
            print("使い方: todoist.py add \"タスク名\"")
            sys.exit(1)
        add_task(args[1])

    elif cmd == "done":
        if len(args) < 2:
            print("使い方: todoist.py done <task_id>")
            sys.exit(1)
        complete_task(args[1])

    else:
        print(f"不明なコマンド: {cmd}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
