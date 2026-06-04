---
title: Horizon 接入指南
source: 本地
tags: [horizon, 接入, 信息搜集]
created_at: 2026-06-02
updated_at: 2026-06-02
layer: C
---

# Horizon 接入指南

> 配套 Skill：[.claude/skills/信息搜集/SKILL.md](.claude/skills/信息搜集/SKILL.md)
>
> Horizon 是视频作者 Xuan 酱引用的开源 AI 信息收集系统，地址：https://github.com/Thysrael/Horizon.git
>
> 本文档把视频里「让 Codex 引导我配 Horizon」的过程落成可执行清单 + 提示词，等你外网环境时跑。

---

## 1. 一次性硬件准备

### 1.1 克隆仓库

```bash
cd "/Users/pengyinyu/重要备份/学习资料"
git clone https://github.com/Thysrael/Horizon.git Horizon
cd Horizon
ls -la    # 确认 clone 成功
```

### 1.2 申请 API Key（视频原文里点名了的）

| 平台 | 用途 | 申请地址 |
|---|---|---|
| DeepSeek | 摘要 / 分类 / 评分（主力 LLM） | https://platform.deepseek.com/api_keys |
| GitHub PAT | 抓 GitHub Trending / repo | https://github.com/settings/tokens |
| 飞书（可选） | 飞书文档 / 会议纪要 | https://open.feishu.cn/app |

按你订阅的信息源再加：
- X / Twitter API（要付费）
- 公众号 RSS（用 WeRSS / feeddd 之类的代理）
- 小红书（视频里用 Xiaohongshu importer，不走 Horizon）
- 知乎 / Hacker News（大多免 Key）

### 1.3 写入配置

在 `Horizon/` 下复制一份示例配置：

```bash
cp horizon.config.example.yaml horizon.config.yaml
```

按 Codex 引导填入：

```yaml
providers:
  llm:
    type: deepseek
    api_key: sk-xxxxxxxx
  github:
    token: ghp_xxxxxxxx

feeds:
  - name: ai_industry_daily
    type: rss
    sources:
      - https://hnrss.org/newest?q=AI
      - https://www.jiqizhixin.com/rss
    output: "../A-原始/AI日报/YYYY-MM-DD.md"
    schedule: "0 8 * * *"

  - name: github_trending
    type: github
    query: "language:python stars:>100"
    output: "../A-原始/GitHub趋势/YYYY-MM-DD.md"
    schedule: "0 9 * * *"
```

---

## 2. 一次性 Codex 引导

把以下整段提示词贴给 Codex（连击三步走）：

### 2.1 安装 & 初始化

```
我是一名 AI 自媒体博主，帮我配置这个 AI 信息收集系统：
https://github.com/Thysrael/Horizon.git
需要我向你提供密钥或者其他内容的部分，你可以引导我。
其余你能做的你可以提前做好。
```

> Codex 会读 Horizon README，引导你 clone / 装依赖 / 起服务。

### 2.2 引导申请 API Key

> Codex 一般会问：「请把 DeepSeek / GitHub Token 提供给我。」
> 你申请好之后直接回贴，Codex 会写进 `horizon.config.yaml`。

### 2.3 触发一次抓取测试

```
身份：AI 自媒体博主，方向：行业前沿 + 工具评测。
请跑一次 ai_industry_daily 源的抓取，结果输出到 A-原始/AI日报/今天的日期.md。
抓取完后，告诉我：
1. 抓到了几条
2. 每条一句话摘要
3. 抓取耗时
```

### 2.4 配定期任务

视频里推荐每周五 17:00 跑一次复盘，但抓取可以更频繁：

```bash
# macOS launchd（推荐）
crontab -e
# 每天 8:00 抓 AI 日报
0 8 * * * cd "/Users/pengyinyu/重要备份/学习资料/Horizon" && python -m horizon.cli run --feed ai_industry_daily
# 每天 9:00 抓 GitHub 趋势
0 9 * * * cd "/Users/pengyinyu/重要备份/学习资料/Horizon" && python -m horizon.cli run --feed github_trending
```

> 具体 CLI 命令名以 Horizon README 为准。

---

## 3. 跟 Codex 其他 Skill 的联动

### 3.1 抓 → 蒸馏 闭环

```
A-原始/AI日报/2026-06-02.md  ─┐
A-原始/GitHub趋势/2026-06-02.md ─┴─→  定期蒸馏 Skill（每周五 17:00）
                                         ↓
                              B-处理后/每周蒸馏/2026-06-02-第N期.md
                                         ↓
                              选题价值判断 Skill
                                         ↓
                              D-输出/选题报告/2026-06-02-AI日报分析.md
```

### 3.2 文风沉淀闭环

```
D-输出/历史文章/*.md  ──→  文风蒸馏 Skill  ──→  C-方法库/文风/<作者>/SKILL.md
                                                       ↓
                              新文章（文风 Skill + 选题 + 配图 Skill）
                                                       ↓
                                            D-输出/新文章/...
```

---

## 4. 故障排查

| 症状 | 排查 |
|---|---|
| 抓取为空 | 检查 output 路径是否绝对、目录是否存在、磁盘是否满 |
| API 401 | Token 过期或填错，Codex 引导你重新设置 |
| 时区错乱 | 全部用 Asia/Shanghai 显式指定，cron 用 TZ=Asia/Shanghai |
| 重复抓取 | 加 dedup: true 到 feed 配置，按 URL 哈希去重 |

---

## 5. 配套外网环境准备

1. 装 Python 3.10+（Codex 系统里 python3 是 3.9.6，建议 brew install python@3.12）
2. 装 Poetry / uv（依赖管理）
3. 装 ripgrep（Horizon 用得上）
4. 确认 Codex 桌面端能 ping 通 https://api.deepseek.com

---

## 6. 验收清单

- [ ] 跑一次 horizon.cli run --feed ai_industry_daily 能产生 A-原始/AI日报/YYYY-MM-DD.md
- [ ] 文件里至少 5 条有效新闻
- [ ] 跑一次 Codex 的「定期蒸馏」Skill 提示词，能消费这份日报并产生 B-处理后/每周蒸馏/...
- [ ] 跑一次 Codex 的「选题价值判断」Skill，能基于蒸馏结果产出 D-输出/选题报告/...

跑通这 4 步 = Horizon 接入完成。


## 实测记录（2026-06-03）

- 成功 clone 仓库（`/Users/pengyinyu/重要备份/学习资料/Horizon`）
- uv sync 成功（Python 3.11，依赖全部装好）
- config.json 已改：provider=minimax, model=MiniMax-M3, base_url=http://127.0.0.1:15721/v1
- 跑了 `uv run horizon --hours 24`，成功：
  - Fetch 11 条 HN 内容
  - 分析全部过 AI 评分（10/11 ≥ 5.0）
  - 日报落地：`data/summaries/horizon-2026-06-03-zh.md`
  - 总消耗：16671 tokens（MiniMax-M3）
- enrich 阶段（DuckDuckGo 搜索）在沙盒被 SIGTERM，跳过了（patch orchestrator 127 行跳过 enrich）
- 日报已搬到 vault：`A-原始/AI日报/2026-06-03-HN日报.md`
