---
name: 跨平台导入
description: 通过 Importer 插件把 Notion / Evernote / Bear / Apple Notes 等平台的数据导入到 A-原始/。当用户提到「Notion」「导入 Notion」「Evernote」「Bear」「Importer」「迁移笔记」时触发。
---

# 跨平台导入 Skill

## 触发场景
- 用户希望把 Notion 页面、数据库导出到 Obsidian
- 用户希望把 Evernote / Bear / Apple Notes 历史笔记迁入 vault
- 用户做平台迁移（云笔记 → 本地 Obsidian）

## 前置条件
- 已安装并启用 Obsidian 社区插件 Importer
  - 安装路径：Obsidian → Settings → Community plugins → Browse → 搜 Importer → Install → Enable
- 源平台已导出对应格式：
  - Notion：Settings → Export all → Markdown and CSV
  - Evernote：Export as .enex
  - Bear：File → Export Notes → Markdown

## 工作流
1. 用户在 Codex 中提供源文件路径或 Notion 导出 zip
2. Codex 调用 Importer（通常用其命令行模式）转换
3. 转换后落 A-原始/跨平台/平台名/，并把附件（图片、文件）一并归位
4. Codex 统一补 frontmatter：source 为平台名、imported_at、original_tags

## 提示词模板
```
请帮我把这份 Notion 导出 zip 导入到 A-原始/Notion/：
zip 绝对路径：[ZIP_PATH]
要求：
- 保留原页面层级（Notion 父子关系 → Obsidian 嵌套文件夹）
- 双链保留
- 附件图片落到 A-原始/Notion/_assets/
- frontmatter 加 source: notion、imported_at: 今天
```

## 落地位置
- 原始导出：vault 根 _inbox/import/
- 整理后：A-原始/Notion/、A-原始/Evernote/、A-原始/Bear/ 等
- frontmatter 字段：source 平台名、imported_at、original_url、tags

## 注意事项
- Notion 的同步块 / 数据库视图不会 100% 转成 Markdown，复杂页面建议用 textutil 或 Pandoc 二次清洗
- Evernote 的 .enex 转 MD 后附件链接需要重定向
- 跨平台导入后建议跑一次双链检查，避免外部链接断链
