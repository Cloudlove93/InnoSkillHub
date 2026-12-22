# 格式转换速查

教学文档常见的互转需求与推荐路线。执行前先确认：目标格式、是否保留排版/图片、批量还是单文件。转换后务必用《智能排版规范》做一次排版校准。

## 一、转换矩阵

| 从 \ 到 | DOCX | PDF | PPTX | Markdown | HTML |
|---|---|---|---|---|---|
| **DOCX** | — | 办公技能导出 / `libreoffice --headless --convert-to pdf` | 走 Word→PPT 重构（见 word2ppt） | `pandoc a.docx -o a.md` | `pandoc a.docx -o a.html` |
| **PDF** | `pandoc a.pdf -o a.docx`（文本型）或 OCR 工具（扫描型） | — | 先转 DOCX 再转 PPT | `pandoc a.pdf -o a.md` | `pandoc a.pdf -o a.html` |
| **PPTX** | 走 PPT→Word 补全（见 ppt2word） | 办公技能导出 / `libreoffice --headless --convert-to pdf` | — | `pandoc a.pptx -o a.md` | `pandoc a.pptx -o a.html` |
| **Markdown** | `pandoc a.md -o a.docx` | `pandoc a.md -o a.pdf` | 先转 DOCX 再转 PPT | — | `pandoc a.md -o a.html` |
| **HTML** | `pandoc a.html -o a.docx` | `pandoc a.html -o a.pdf` | 先转 DOCX | `pandoc a.html -o a.md` | — |

## 二、工具与可用性

- **办公文档技能（首选）**：生成/导出 `.docx`、`.pptx`、`.pdf` 用 `tencent-docx` / `tencent-pptx` / `tencent-local-office-edit`，排版最可控
- **pandoc**：文本类互转利器，本机若未安装用 `brew install pandoc` 或 `npm i -g pandoc`（视环境）
- **libreoffice headless**：批量 docx/pdf/pptx 互转，命令：
  ```bash
  libreoffice --headless --convert-to pdf 教案.docx
  libreoffice --headless --convert-to docx 课件.pdf
  ```
- **扫描版 PDF**：先 OCR（如 `pdftotext` 无效时需 OCR 工具）再转

## 三、执行原则

1. 优先用本机已装工具；缺失时回退到办公技能或提示用户安装
2. 转换后**必做排版校准**：字体、字号、行距、对齐、中英文空格
3. 图片/图表：确认随文档迁移，缺失则标注占位
4. 批量转换：先小批量试 1 个文件验证效果，再全量
5. 涉及敏感学校/学生信息：转换前脱敏

## 四、DOCX ↔ PPTX 特别提醒

这两类**不要做机械转**（直接复制会丢失语义、排版崩坏）：
- Word→PPT：按 `word2ppt.md` 重构为要点化课件
- PPT→Word：按 `ppt2word.md` 补全教学要素成教案
