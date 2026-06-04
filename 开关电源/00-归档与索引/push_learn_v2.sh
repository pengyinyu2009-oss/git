#!/bin/bash
#============================================================
# 开关电源学习推送脚本 v2（使用转换后的MD文档）
#============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"
DOC_DIR="$BASE_DIR/02-文档库"
PLAN_FILE="$SCRIPT_DIR/study_plan.json"
OUT_DIR="$SCRIPT_DIR/推送内容"

# 飞书配置
APP_ID="cli_aaaa93687cb89ce2"
APP_SECRET="9DwmKumO89vr75PMPhJAjbMHNElN55d7"
CHAT_ID="oc_9dfbb32119a220c2099010ddadf53e4e"

mkdir -p "$OUT_DIR"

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

# 读取当天学习内容
get_today_content() {
    local date="$1"
    python3 - "$PLAN_FILE" "$date" << 'PYEOF'
import json, sys
plan_file, date = sys.argv[1], sys.argv[2]
with open(plan_file, 'r', encoding='utf-8') as f:
    plan = json.load(f)
day = next((d for d in plan['entries'] if d.get('date','') == date), None)
if day:
    msg = f"📅 {day['date']} | 第{day['day']}天\n\n"
    msg += f"🔌 主题：{day['topic']}\n\n"
    msg += f"📖 学习内容：\n"
    for c in day['content']:
        msg += f"  • {c}\n"
    msg += f"\n🎯 今日目标：{day['goals'][0] if day['goals'] else ''}\n"
    msg += f"\n💭 思考题：{day['questions'][0] if day['questions'] else ''}\n"
    print(msg)
PYEOF
}

# 主程序
TOKEN=$(get_token)
TODAY=$(date +%Y-%m-%d)
CONTENT=$(get_today_content "$TODAY")

if [ -n "$CONTENT" ]; then
    echo "发送：$CONTENT"
    send_feishu "$CONTENT" "$TOKEN"
    echo -e "\n✅ 推送成功"
else
    echo "今天没有学习内容"
fi
