---
name: AGENTS
description: Codex 在本 vault 的全局工作流规范。基于「卡帕西自生长知识库」理论 + Xuan 酱 10 大技能。所有在本 vault 里的 Codex 操作都应先读这份文件。
---

# Codex × Obsidian 自生长知识库 — AGENTS.md

这是本 vault 的 Codex 行为总规范。**所有 Codex 任务开始前都应先读这份文件**。

---

## 1. vault 根目录结构

```
<vault-root>/
├── A-原始/        # 未经处理的原始资料（网页、论文、截图、视频字幕、会议纪要、抓取日报等）
├── B-处理后/      # AI 消化后提炼出的结构化笔记、概念、MOC
├── C-方法库/      # 可复用的 Skill、模板、文风、评分表
├── D-输出/        # 最终产物（文章、PPT、报告、视频、选题报告）
├── .claude/       # Codex 项目级 skills / agents / commands 配置
├── .obsidian/     # Obsidian 配置（**Codex 不要写这里**）
└── AGENTS.md      # 本文件
```

### 目录命名 & 写入约定
- **永远不要**往 `.obsidian/`、`.claude/`、`node_modules/` 写业务内容
- 写入前检查目标父目录是否存在，不存在就先 `mkdir -p`
- 文件名清洗：去掉 `/` `\` `?` `#` `&` `<` `>` `|` `:`
- 同一时间大批量写入前，先 `git status` 看一下，避免覆盖用户正在改的内容

---

## 2. 双向工作流：A → B → C → D

```
A-原始  --定期蒸馏-->  B-处理后  --文风/选题-->  D-输出
                          \                       /
                           -----高频方法论----- C-方法库
                                                  |
                              <--- Skill 沉淀 ---/
```

### Codex 默认行为

| 用户动作 | Codex 落到 | 用哪个 Skill |
|---|---|---|
| 「抓取 XX 行业日报」 | A-原始/XX日报/ | 信息搜集 |
| 「把这条小红书导入」 | A-原始/小红书/ | 小红书导入 |
| 「剪藏这条链接」 | A-原始/网页/ | 网页剪藏 |
| 「下载这个飞书文件夹」 | A-原始/飞书/ | 飞书文档 |
| 「导入这份 Notion」 | A-原始/Notion/ | 跨平台导入 |
| 「把这一批 docx 转 md」 | A-原始/Word/ | Word转MD |
| 「每周五帮我复盘」 | B-处理后/每周蒸馏/ | 定期蒸馏 |
| 「这个选题值不值得做」 | D-输出/选题报告/ | 选题价值判断 |
| 「学 X 的文风写一篇」 | C-方法库/文风/X/ + D-输出/ | 文风蒸馏 |
| 「给这篇文章配图 / 做 PPT / 做视频」 | D-输出/<文章>/_assets/ 或 D-输出/PPT/ 或 D-输出/视频/ | 可视化输出 |

---

## 3. frontmatter 规范

所有 vault 里的 Markdown 笔记建议带 frontmatter：

```yaml
---
title: <标题>
source: <url|platform|origin>
url: <原始链接>
tags: [tag1, tag2]
created_at: YYYY-MM-DD
updated_at: YYYY-MM-DD
source_files: [<A-原始/.../xxx.md>]   # 仅 B 层笔记用，回链到 A 原始素材
layer: A|B|C|D
---
```

### 层标识
- **A 层**：原始。`layer: A` `source` 必须有
- **B 层**：处理后。`layer: B` `source_files` 必须有（指向 A 层具体文件）
- **C 层**：方法。`layer: C` `template_for: <可复用场景>`
- **D 层**：输出。`layer: D` `related_skills: [skill1, skill2]`

---

## 4. 双链 & 反向链接规则

- Codex 写笔记时**主动插入双链** `[[ ]]`（写到 B/C 层时尤其重要）
- **写前检查**：「这个双链的目标笔记是否存在」——不存在就先建占位
- B 层笔记必带 `source_files`，避免蒸馏产物与原始素材失联
- C 层方法 Skill 不双链具体业务笔记（保持通用）

---

## 5. 已配置 Skill 清单

本 vault 已落 11 个 skill，全部在 `.claude/skills/`：

| Skill | 用途 | 默认落点 |
|---|---|---|
| 信息搜集 | Horizon 定时抓取 | A-原始/AI日报/ |
| 小红书导入 | 小红书笔记导入 | A-原始/小红书/ |
| 网页剪藏 | Clipper 剪藏 + 字幕 | A-原始/网页/ |
| 飞书文档 | 飞书 CLI 批量下载 | A-原始/飞书/ |
| 跨平台导入 | Notion / Evernote / Bear | A-原始/Notion/ 等 |
| Word转MD | Docxer / Pandoc | A-原始/Word/ |
| 知识迭代 | Karpathy 机制方案 | vault 根 / B-处理后/ |
| 定期蒸馏 | 每周自动复盘 | B-处理后/每周蒸馏/ |
| 选题价值判断 | 选题评估报告 | D-输出/选题报告/ |
| 文风蒸馏 | 作者风格提炼 | C-方法库/文风/<作者>/ |
| 可视化输出 | 配图 / PPT / 视频 | D-输出/PPT/ D-输出/视频/ |

调用方式（在 Codex / Claudian 插件里）：

```
请你基于 选题价值判断 Skill，帮我分析 <选题>
请你调用 定期蒸馏 Skill 跑本周复盘
```

---

## 6. Codex 联通 Obsidian

本 vault 已通过 **Claudian 插件** 联通 Codex：
- 桌面 Codex 信任本项目目录（`trust_level: trusted`）
- 沙盒策略：`danger-full-access`（Codex 在本 vault 可读 / 写 / 跑命令）
- 任何 Codex 写入本 vault 的内容，Obsidian 打开后**自动刷新**（双向同步）

### 已知约束
- Codex 沙盒**默认不通外网**：克隆 Horizon、装插件、申请 API Key 都需用户在外网环境手动做
- 飞书 CLI 鉴权 token 2 小时过期，长任务需手动刷新
- 大批量写入（>100 个文件）建议先跑一次 dry-run 试写 1-2 个文件

---

## 7. 不要做的事

- 不要修改 `.obsidian/workspace.json`、`.obsidian/app.json`（会破坏 Obsidian 工作区）
- 不要把 API Key / Token 写进 frontmatter 或正文
- 不要把 `【教程】用Codex Obsidian搭建卡帕西同款自生长知识库.pdf` 这类素材文件移到 A/B/C/D 内（保留在 vault 根作为参考）
- 不要在没有 source 文件的情况下凭空创建 B 层笔记（违反「B 来源于 A」的契约）
- 不要替用户做「选题推荐」时省略反方观点（参考 `选题价值判断` Skill）

---

## 8. 后续接入清单（需外网）

参考 `Horizon接入指南.md`：
- [ ] 克隆 Horizon：`git clone https://github.com/Thysrael/Horizon.git`
- [ ] 申请 DeepSeek API Key
- [ ] 申请 GitHub Personal Access Token
- [ ] 安装飞书 CLI + 飞书应用授权
- [ ] Obsidian 装 Xiaohongshu importer / Clipper / Importer / Docxer / Presentations / hyperframes
- [ ] Codex 桌面端配置 定期蒸馏 cron（每周五 17:00）

---

## 9. 修订记录

- 2026-06-02：基于「【教程】用Codex+Obsidian搭建卡帕西同款自生长知识库」（Xuan 酱 2026.5.29）首次落地
