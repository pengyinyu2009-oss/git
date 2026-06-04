---
name: Word转MD
description: 通过 Docxer 插件或 Pandoc 把 Word / .docx 文件批量转成 Markdown，落到 A-原始/。当用户提到「Word 转 Markdown」「docx 转 md」「.doc」「Docxer」「Pandoc」时触发。
---

# Word 转 Markdown Skill

## 触发场景
- 用户有一批 .docx 资料想统一进 vault
- 用户从飞书 / 邮件 / 网盘下载到的文档是 Word 格式
- 用户做论文 / 报告的归档

## 前置条件
- 任一即可：
  - Obsidian 社区插件 Docxer（最省事，Obsidian 内右键转换）
  - 系统装 pandoc（brew install pandoc）
- Codex 能跑 pandoc 命令

## 工作流
1. 用户提供 .docx 路径或目录
2. Codex 选择转换方式：
   - 单文件 → 调 Docxer
   - 批量 → find . -name '*.docx' -exec pandoc -o {}.md {} \;
3. 转换后文件落到 A-原始/Word/原标题.md
4. frontmatter 补：source: docx、converted_at
5. 清理 pandoc 输出的特殊 div、空行

## 提示词模板
```
请把 /Users/[USER]/Downloads/word-batch/ 下的所有 .docx 转成 Markdown：
- 输出目录：A-原始/Word/
- 保留原文件名（去后缀）
- 嵌入的图片导出到 A-原始/Word/_assets/
- 表格用 GFM 语法
- frontmatter 加上 source: docx, converted_at: 今天
```

## 落地位置
- 原始 .docx：A-原始/Word/_source/（可选保留）
- 转换后：A-原始/Word/原标题.md
- 附件：A-原始/Word/_assets/

## 注意事项
- Word 里的智能图形 SmartArt pandoc 转出来常常是占位文本，建议人工 review
- .doc（老格式）转 .docx 优先用 textutil：textutil -convert docx in.doc out.docx
- Pandoc 转换中文时记得加 --from docx --to gfm --wrap=none
- 批处理时建议分批（每批 50 篇）避免 OOM
