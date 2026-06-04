#============================================================
# push_config.sh — 飞书推送配置
# 请将 FEISHU_WEBHOOK 替换为你的机器人 Webhook 地址
#============================================================

# 飞书 Webhook 地址（必填，格式：https://open.feishu.cn/open-apis/bot/v2/hook/...)
FEISHU_WEBHOOK="https://open.feishu.cn/open-apis/bot/v2/hook/cli_a926eba125389cb0"

# 是否启用飞书推送（yes/no）
FEISHU_ENABLED="yes"

# 是否启用 macOS 系统通知（yes/no）
MACOS_ENABLED="yes"

# 每日推送时间（24小时制，小时:分钟）
PUSH_HOUR="08"
PUSH_MINUTE="00"

# 声音提醒（macOS通知音效：默认/Basso/Breeze/...，留空则无声音）
NOTIFY_SOUND=""
