---
name: 小红书导入
description: 通过 Xiaohongshu importer 插件把小红书笔记链接或导出文件导入到 A-原始/。当用户提到「小红书」「笔记」「xiaohongshu」「导入小红书」时触发。
---

# 小红书导入 Skill

## 触发场景
- 用户发来一个小红书链接，希望把笔记内容抓到 vault
- 用户批量导出小红书笔记，需要结构化入库
- 用户希望把「收藏的小红书」作为 A-原始 层的素材来源

## 前置条件
- 已安装并启用 Obsidian 社区插件：**Xiaohongshu importer**
  - 安装路径：Obsidian → Settings → Community plugins → Browse → 搜 "Xiaohongshu importer" → Install → Enable
- 联网（部分版本需要登录态）

## 工作流
1. 用户输入：把这条小红书笔记导入 vault：`<xiaohongshu-url>`
2. Codex 引导用户在 Obsidian 中通过 Xiaohongshu importer 完成导入
3. 导入后的 Markdown 文件默认进入 vault 根目录，移动到 `A-原始/小红书/` 并按 `YYYY-MM-DD-标题.md` 命名
4. Codex 可以继续调用 `文风蒸馏` 或 `选题价值判断` 进一步处理

## 提示词模板
```
请你帮我把这条小红书笔记导入到 A-原始/小红书/：
URL：<xiaohongshu-url>
要求：
- 文件名格式：YYYY-MM-DD-标题.md
- 保留原始图片链接
- 抽出 tags，落到 frontmatter
```

## 落地位置
- 导入文件：`A-原始/小红书/YYYY-MM-DD-标题.md`
- frontmatter 建议字段：`source: xiaohongshu` `url: ...` `tags: [...]` `imported_at: YYYY-MM-DD`

## 注意事项
- 小红书有反爬，建议单次导入不超过 20 篇
- 平台 URL 经常带追踪参数，记得剥离 `?xsec_token=...` 等后再存档
- 导入后建议用 `双链检查` AGENTS.md 规则，避免链接到未存在的笔记名
