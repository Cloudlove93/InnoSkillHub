# paper.json 格式与核对规则

`paper.json` 是命题完成后的整卷数据，`paper_check.py` 用它与细目表逐项核对，`export_paper.py` 用它导出三件交付物。完整样例见 [examples/paper-sample.json](../examples/paper-sample.json)。

## 结构

```json
{
  "title": "八年级数学 二次根式 单元诊断测验",
  "subject": "八年级数学",
  "duration_min": 30,
  "total_score": 50,
  "sections": [
    {
      "name": "一、选择题",
      "type": "选择题",
      "instructions": "本大题共 8 小题，每小题 3 分。",
      "questions": [
        {
          "no": 1, "kp": "二次根式的概念与有意义条件", "difficulty": "基础", "score": 3,
          "stem": "下列式子中，一定是二次根式的是（　　）",
          "options": {"A": "√(−3)", "B": "√(a²+1)", "C": "∛5", "D": "√x"},
          "answer": "B",
          "analysis": "a²+1>0 恒成立，故 √(a²+1) 一定是二次根式。"
        }
      ]
    },
    {
      "name": "三、解答题",
      "type": "解答题",
      "questions": [
        {
          "no": 12, "kp": "二次根式的乘除", "difficulty": "中档", "score": 7,
          "stem": "计算：√12×√3÷√2",
          "answer": "3√2",
          "rubric": [
            {"point": "√12×√3=√36=6", "score": 3},
            {"point": "6÷√2=6√2/2", "score": 3},
            {"point": "化为最简结果 3√2", "score": 1}
          ]
        }
      ]
    }
  ]
}
```

## 字段说明

| 位置 | 字段 | 必填 | 说明 |
|---|---|---|---|
| 顶层 | `title` | 是 | 试卷标题，用于卷头 |
| 顶层 | `subject` / `duration_min` | 否 | 卷头显示学科与考试时间 |
| 顶层 | `total_score` | 是 | 卷面总分，须等于各题分值合计，也须等于细目表 `total_score` |
| 大题 | `name` | 是 | 如「一、选择题」 |
| 大题 | `type` | 是* | 题型；须与细目表 `cells[].type` 写法完全一致。题目内写了 `type` 时以题目为准 |
| 大题 | `instructions` | 否 | 答题说明，导出到试卷 |
| 题目 | `no` | 是 | 整数题号，全卷从 1 连续、不重复 |
| 题目 | `kp` | 是 | 知识点，须是细目表中的 `name` |
| 题目 | `difficulty` | 是 | 基础 / 中档 / 较难（容易、简单、难等写法会归一化） |
| 题目 | `score` | 是 | 正数；须是细目表对应格的 `score_each` |
| 题目 | `stem` | 是 | 题干 |
| 题目 | `options` | 选择题必填 | 对象，键为选项字母 |
| 题目 | `answer` | 是 | 选择题写字母（多选写如 `"AC"`）；其它题写答案文本 |
| 题目 | `rubric` | 主观题必填 | 给分点列表 `[{point, score}]`，分值合计须等于本题 `score` |
| 题目 | `analysis` | 否 | 解析，只导出到答案文件 |

主观题指题型含：简答、论述、解答、计算、案例、证明、作文、分析题、材料。

## paper_check.py 核对项

```bash
python scripts/paper_check.py <paper.json> --blueprint <blueprint.json> [--json]
```

退出码 0 无 ERROR、可导出；1 有 ERROR；2 输入文件不存在或 JSON 无法解析。

| 代码 | 级别 | 检查 |
|---|---|---|
| E1 | ERROR | 各题分值合计 ≠ 试卷总分，或试卷总分 ≠ 细目表总分 |
| E2 | ERROR | 每个（知识点, 题型, 难度）格的题数与细目表不一致 |
| E3 | ERROR | 单题分值不是细目表该格的 `score_each` |
| E4 | ERROR | 缺答案，或选择题答案字母不在选项中 |
| E5 | ERROR | 主观题缺 `rubric`，或给分点合计 ≠ 本题分值 |
| E6 | ERROR | 题号重复或不从 1 连续 |
| E7 | ERROR | 知识点不在细目表中 |
| E8 | ERROR | 必填字段缺失或类型错误（该题跳过其余检查） |
| W1 | WARN | 选择题（≥5 道单选）中某一答案字母占比超过 40% |
| W2 | WARN | 连续 4 道及以上选择题答案为同一字母 |
| W3 | WARN | 两道题题干相同或高度相似（相似度 ≥ 0.9） |
| W4 | WARN | 同题选项内容重复 |
| W5 | WARN | 出现「以上都对 / 以上都不对」等命题规范禁用选项 |

## export_paper.py 导出

```bash
python scripts/export_paper.py <paper.json> --blueprint <blueprint.json> --out <目录> [--format auto|office|text] [--force]
```

- 导出前自动运行上表核对；有 ERROR 时拒绝导出（退出码 1）。`--force` 可强制导出，但字段缺失（E8）时仍无法导出。
- `office`：`试卷.docx`、`参考答案与评分标准.docx`（需 `python-docx`）、`双向细目表.xlsx`（需 `openpyxl`）；缺库退出码 3 并给出安装命令。
- `text`：`.md` 与 `.csv`（UTF-8 带 BOM，Excel 可直接打开），零依赖。
- `auto`（默认）：有库的产物出 office 格式，缺库的产物单独降级为 text 并提示安装命令。
- 试卷不含答案、解析与给分点；双向细目表含「逐题登记」与「汇总」（难度、知识点分值占比）两部分。
