#!/usr/bin/env python3
"""
study_picker.py — 根据日期选取今日学习内容
读取 study_plan.json，按 day 字段匹配当天内容输出。
"""
import sys
import json
from datetime import date, datetime

def get_day_of_year(d=None):
    d = d or date.today()
    return (d - date(d.year, 1, 1)).days + 1

def get_plan_day(total_days=90):
    # 今天是年内第几天，取模（循环）
    return ((get_day_of_year() - 1) % total_days) + 1

def load_plan(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    if len(sys.argv) < 2:
        print("用法: study_picker.py <plan.json>")
        sys.exit(1)

    plan = load_plan(sys.argv[1])
    today = get_plan_day(plan.get("total_days", 90))
    today_str = date.today().strftime("%Y年%m月%d日")

    # 找今日内容
    entry = None
    for e in plan.get("entries", []):
        if e.get("day") == today:
            entry = e
            break

    if not entry:
        print(f"[WARN] Day {today} 无内容，使用默认内容")
        entry = plan.get("entries", [])[0]

    # 输出：第1行=标题，第2行=副标题，第3行起=正文
    print(f"Day {today} · {today_str}")
    print(f"第{today}天 / 共{plan.get('total_days',90)}天")
    print()
    print(f"📖 今日主题：{entry.get('topic','')}")
    print()
    print("【学习内容】")
    for item in entry.get("content", []):
        print(f"  • {item}")
    print()
    print("【今日目标】")
    for goal in entry.get("goals", []):
        print(f"  ☐ {goal}")
    print()
    print("【思考题】")
    for i, q in enumerate(entry.get("questions", []), 1):
        print(f"  {i}. {q}")
    print()
    print("【参考文件】")
    for ref in entry.get("references", []):
        print(f"  → {ref}")
    print()
    print(f"💡 座右铭：{plan.get('motto','')}")

if __name__ == "__main__":
    main()
