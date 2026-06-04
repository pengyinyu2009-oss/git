---
name: 信息搜集
description: 通过 Horizon 开源项目定时抓取外部信息（AI 行业、新闻、GitHub 趋势等）并存入 A-原始/。当用户提到「抓取」「定时任务」「信息搜集」「AI 日报」「行业热点」「Horizon」时触发。
---

# 信息搜集 Skill

## 触发场景
- 用户想配置定时抓取外部信息（AI 行业日报 / 周报、GitHub Trending、新闻聚合等）
- 用户提到「Horizon」「Thysrael」或希望自动化收集某个主题的资料
- 用户希望把信息源（小红书、知乎、GitHub、Hacker News 等）汇总进 vault

## 前置条件
- 已安装 Horizon：https://github.com/Thysrael/Horizon.git
- 已申请并配置好以下至少一项 API Key（视信息源）：
  - DeepSeek（用于信息筛选 / 摘要）
  - GitHub Personal Access Token
  - 各信息源平台（小红书 / 知乎 / X / 公众号等）的开放凭据
- Codex 可访问本 vault（已通过 Claudian 插件联通）

## 工作流
1. 用户提出需求，例如：`我是 AI 自媒体博主，请每天帮我搜集 AI 行业热点，并把日报推送到 A-原始/AI日报/`
2. Codex 引导用户：
   - 确认 Horizon 仓库已克隆（参见 `Horizon接入指南.md`）
   - 申请 / 提供所需 API Key
   - 在 `horizon.config.yaml` 启用对应信息源与抓取频率
   - 设置输出目录映射：`A-原始/AI日报/` `A-原始/GitHub趋势/` 等
3. Horizon 按 cron / 定时任务触发抓取
4. 抓取结果以 Markdown 文件落到 `A-原始/` 对应子目录
5. 下一轮 `定期蒸馏` Skill 会自动消化这些素材

## 提示词模板
```
我是 AI 自媒体博主，请帮我配置这个 AI 信息收集系统：
https://github.com/Thysrael/Horizon.git
需要我向你提供密钥或者其他内容的部分，你可以引导我。
其余你能做的你可以提前做好。
身份：AI 自媒体博主，方向：行业前沿 + 工具评测。
抓取频率：每天一次，时间：早上 8:00。
输出目录：A-原始/AI日报/
```

## 落地位置
- 抓取结果：`A-原始/AI日报/YYYY-MM-DD.md`、`A-原始/GitHub趋势/...` 等
- Horizon 配置：`./horizon.config.yaml`（项目根或子目录）
- 抓取日志：`./logs/horizon/`（可选）

## 注意事项
- 沙盒环境无法直接执行抓取；需用户外网环境下 `git clone Horizon` 后再让 Codex 引导配置
- API Key 写在本地 `horizon.config.yaml` 或环境变量，不要提交到 Git
- 抓取频率不要过高，遵守各信息源 robots / rate limit
- 与 `定期蒸馏` Skill 配合使用：蒸馏任务会自动读取 `A-原始/AI日报/` 最新一周的内容
