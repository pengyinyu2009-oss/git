#!/usr/bin/env python3
"""开关电源学习推送脚本（每日8:00自动执行）"""
import urllib.request, json, datetime

APP_ID = "cli_aaaa93687cb89ce2"
APP_SECRET = "9DwmKumO89vr75PMPhJAjbMHNElN55d7"
CHAT_ID = "oc_9dfbb32119a220c2099010ddadf53e4e"
PLAN_FILE = "/Users/pengyinyu/重要备份/学习资料/开关电源/00-归档与索引/study_plan.json"

def get_token():
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        data=json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode(),
        headers={"Content-Type": "application/json"}
    )
    return json.loads(urllib.request.urlopen(req).read())["tenant_access_token"]

def send_msg(token, text):
    data = {
        "receive_id": CHAT_ID,
        "msg_type": "text",
        "content": json.dumps({"text": text})
    }
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
    )
    resp = json.loads(urllib.request.urlopen(req).read())
    return resp["code"] == 0

def get_today_content():
    with open(PLAN_FILE, 'r', encoding='utf-8') as f:
        plan = json.load(f)
    
    start_date = datetime.date(2026, 6, 4)
    today = datetime.date.today()
    day_num = (today - start_date).days + 1
    
    if day_num < 1 or day_num > plan['total_days']:
        return f"今天不在学习计划范围内（第1天从6月4日开始）"
    
    day = next((d for d in plan['entries'] if d['day'] == day_num), None)
    if not day:
        return f"未找到第{day_num}天的学习内容"
    
    study_date = start_date + datetime.timedelta(days=day_num-1)
    msg = f"📅 {study_date.strftime('%m月%d日')} | 第{day['day']}天\n\n"
    msg += f"🔌 主题：{day['topic']}\n\n"
    msg += f"📖 学习内容：\n"
    for c in day['content']:
        msg += f"  • {c}\n"
    msg += f"\n🎯 今日目标：{day['goals'][0] if day['goals'] else '深入理解'}\n"
    msg += f"\n💭 思考：{day['questions'][0] if day['questions'] else ''}\n"
    msg += f"\n📂 参考：{', '.join(day['references'][:2]) if day['references'] else ''}\n"
    return msg

if __name__ == "__main__":
    token = get_token()
    content = get_today_content()
    print(f"推送内容：\n{content}")
    if send_msg(token, content):
        print("\n✅ 推送成功")
    else:
        print("\n❌ 推送失败")
