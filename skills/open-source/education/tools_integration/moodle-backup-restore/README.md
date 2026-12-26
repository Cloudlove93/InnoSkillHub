# moodle-backup-restore

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 教学工具与平台集成<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.703`（不是质量分）

## 使用场景

教学工具与平台集成：Use when adding or fixing Moodle backup/restore support in a plugin — backup/moodle2/ tasks and stepslib files, backup_nested_element, set_source_table, annotate_ids, annotate_files, userinfo, restore_path_element, proce

Use when adding or fixing Moodle backup/restore support in a plugin — backup/moodle2/ tasks and stepslib files, backup_nested_element, set_source_table, annotate_ids, annotate_files, userinfo, restore_path_element, process_* methods, apply_activity_instance, set_mapping, get_mappingid, add_related_files, encode_content_links, decode rules, restore log rules, backup_local_plugin, block/qtype/format backup, and backup_controller/restore_controller tests.

## 来源与许可

- 原仓库：`SaadRahman01/claude-moodle-dev`
- 仓库内路径：`skills/moodle-backup-restore`
- 固定 commit：`8d4e160450a0537c16b98b3286fcd3b85fc047a9`
- 来源链接：<https://github.com/SaadRahman01/claude-moodle-dev/tree/8d4e160450a0537c16b98b3286fcd3b85fc047a9/skills/moodle-backup-restore>
- 作者/组织：SaadRahman01
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 46 |
| 更新天数 / 窗口 | 12 / 120 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.900 | 0.11 |
| repo_signal | 0.334 | 0.17 |
| education_deliverable | 0.770 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-26T02:52:16.870190+00:00`。第三方内容版权归原作者，按原许可证使用。
