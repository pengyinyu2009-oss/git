---
name: 飞书文档
description: 通过飞书 CLI 把飞书云文档 / 知识库 / 文件夹批量下载并转成 Markdown 入库到 A-原始/。当用户提到「飞书」「feishu」「lark」「下载飞书文档」「飞书云空间」时触发。
---

# 飞书文档 Skill

## 触发场景
- 用户希望把飞书云文档、知识库、文件夹批量下载到本地 vault
- 用户希望把飞书文档转成可被 Codex 处理的 Markdown
- 用户做知识迁移（飞书 → Obsidian）

## 前置条件
- 已安装飞书 CLI：https://www.feishu.cn/feishu-cli
  - 安装命令（Codex 引导）：`帮我安装飞书 CLI：https://open.feishu.cn/document/no_class/mcp-archive/feishu-cli-installation-guide.md`
- 已在飞书开放平台创建自建应用，并拿到 App ID / App Secret
- 已完成 OAuth 授权：`帮我配置飞书应用授权`

## 工作流
1. 用户在 Codex 中提供飞书文档 / 文件夹链接
2. Codex 调用飞书 CLI 下载：
   ```
   帮我下载这个文件夹中的飞书文档：<feishu-url>
   ```
3. 飞书 CLI 把 `.docx` 等格式落地到 vault 临时目录
4. Codex 调用 `Word转MD` Skill 把内容转 Markdown
5. 移动到 `A-原始/飞书/<原标题>.md`，并补 frontmatter

## 提示词模板
```
帮我下载这个飞书文件夹下的所有文档：<feishu-folder-url>
要求：
- 保留原目录结构（每篇单独一个 .md）
- 落到 A-原始/飞书/
- 文件名清洗：去除非法字符
- 飞书原文档链接写到 frontmatter feishu_url
```

## 落地位置
- 临时下载：vault 根 `_inbox/feishu/`
- 整理后：`A-原始/飞书/<子目录>/<原标题>.md`
- frontmatter 字段：`source: feishu` `feishu_url: ...` `downloaded_at: YYYY-MM-DD` `tags: [...]`

## 注意事项
- 飞书 CLI 鉴权 token 默认有效期 2 小时，长任务需要刷新
- 飞书文档内的图片通常以「飞书自建 CDN」链接存在，下载后图片会断链，建议保存时把图片也一并抓回
- 飞书表格（Sheet）不支持转 Markdown，Codex 应当提示用户
- 大文件夹（>500 篇）建议分批下载避免触发限流
