---
name: 网页剪藏
description: 通过 Clipper 插件把任意网页段落、视频字幕一键剪藏到 A-原始/。当用户提到「剪藏」「Clipper」「剪藏网页」「抓字幕」「抓视频字幕」时触发。
---

# 网页剪藏 Skill

## 触发场景
- 用户在浏览网页时看到一段内容想存进 vault
- 用户想保存某个 B 站 / YouTube 视频的字幕
- 用户希望把零散的网络资料统一收进 `A-原始/网页/`

## 前置条件
- 已安装并启用 Obsidian 社区插件：**Clipper**
  - 安装路径：Obsidian → Settings → Community plugins → Browse → 搜 "Clipper" → Install → Enable
- 已安装配套浏览器扩展（Clipper 通常带 Chrome / Edge 扩展）
- 视频字幕需视频平台有 CC / 字幕轨

## 工作流
1. 用户在浏览器中选中段落或打开视频，点击 Clipper 扩展
2. Clipper 把内容推送到 Obsidian 临时收件箱
3. Codex 在收件箱里把文件按 `source` 字段分类：
   - 普通网页 → `A-原始/网页/YYYY-MM-DD-域名-标题.md`
   - 视频字幕 → `A-原始/视频字幕/<平台>-<videoId>.md`
4. 文件名清洗：去掉 `?` `#` `&` 等 URL 危险字符
5. 调用 `文风蒸馏` 进一步整理（如对字幕生成结构化笔记）

## 提示词模板
```
请你把 A-原始/网页/ 里的内容做一次清洗和分类：
1. 去掉文件名里的 URL 特殊字符
2. 提取每篇的 source / url / tags 到 frontmatter
3. 标题超过 30 字的截断
4. 内容里 <script> / <style> / 广告区块全部删除
```

## 落地位置
- 收件箱：Obsidian 临时 inbox（插件默认）
- 整理后：`A-原始/网页/` `A-原始/视频字幕/`
- frontmatter 字段：`source: url|video` `url: ...` `tags: [...]` `clipped_at: YYYY-MM-DD`

## 注意事项
- 视频字幕 OCR 不一定 100% 准确，Codex 处理时不要「替用户总结掉关键论据」
- 同一网页多次剪藏时按 URL 去重（哈希作为 frontmatter `id` 字段）
- Clipper 抓取时建议开启「保留图片」开关，否则视频帧图会丢
