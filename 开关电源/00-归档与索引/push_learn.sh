#!/bin/bash
#============================================================
# 开关电源学习推送脚本
#============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
PLAN_FILE="$SCRIPT_DIR/study_plan.json"

APP_ID="cli_aaaa93687cb89ce2"
APP_SECRET="9DwmKumO89vr75PMPhJAjbMHNElN55d7"
CHAT_ID="oc_9dfbb32119a220c2099010ddadf53e4e"

# 获取飞书访问令牌
get_token() {
    curl -s -X POST "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal" \
        -H "Content-Type: application/json" \
        -d "{\"app_id\":\"$APP_ID\",\"app_secret\":\"$APP_SECRET\"}" | \
        python3 -c "import sys,json; print(json.load(sys.stdin)['tenant_access_token'])"
}

# 发送飞书消息
send_feishu() {
    local msg="$1"
    local token="$2"
    curl -s -X POST "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id" \
        -H "Authorization: Bearer $token" \
        -H "Content-Type: application/json" \
        -d "{\"receive_id\":\"$CHAT_ID\",\"msg_type\":\"text\",\"content\":{\"text\":\"$msg\"}}"
}

# 读取当天学习内容（根据day序号计算日期）
get_today_content() {
    python3 - "$PLAN_FILE" << 'PYEOF'
import json, sys, datetime

plan_file = sys.argv[1]
with open(plan_file, 'r', encoding='utf-8') as f:
    plan = json.load(f)

# 从今天开始计算
start_date = datetime.date(2026, 6, 4)  # 明天开始第1天
today = datetime.date.today()
day_num = (today - start_date).days + 1

if day_num < 1 or day_num > plan['total_days']:
    print("不在学习计划范围内")
    sys.exit(0)

day = next((d for d in plan['entries'] if d['day'] == day_num), None)
if day:
    # 构造日期
    study_date = start_date + datetime.timedelta(days=day_num-1)
    msg = f"📅 {study_date.strftime('%m月%d日')} | 第{day['day']}天\n\n"
    msg += f"🔌 主题：{day['topic']}\n\n"
    msg += f"📖 学习内容：\n"
    for c in day['content']:
        msg += f"  • {c}\n"
    msg += f"\n🎯 今日目标：{day['goals'][0] if day['goals'] else '深入理解'}\n"
    msg += f"\n💭 思考：{day['questions'][0] if day['questions'] else ''}\n"
    msg += f"\n📂 参考：{', '.join(day['references'][:2]) if day['references'] else ''}\n"
    print(msg)
PYEOF
}

# 主程序
TOKEN=$(get_token)
CONTENT=$(get_today_content)

if [ -n "$CONTENT" ] && [[ "$CONTENT" != *"不在学习计划范围内"* ]]; then
    echo "推送内容："
    echo "$CONTENT"
    echo ""
    send_feishu "$CONTENT" "$TOKEN"
    echo "✅ 推送成功"
else
    echo "$CONTENT"
fi
