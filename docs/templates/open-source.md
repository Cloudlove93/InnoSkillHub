# <Skill 名称>

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量分或 verified/recommended）  
**领域**：<domain> / <subcategory>  
**收录类别**：第三类：开源溯源 · **按原许可证使用**  
**受众**：teacher / student / both / other  
**输出格式**：<formats>  
**可编辑性**：editable / image_only / unknown

## 使用场景

写清楚主导交付物和适用场景。

## 来源与固定版本

- 原仓库：`<owner/repo>`（平台原生 Skill 可为空）
- 仓库内路径：`<repo_path>`（如有）
- 固定 commit / 版本：`<40位commit或平台版本号>`
- 来源链接：<公开 URL>
- 作者/组织：<author>
- 平台观测：<ClawHub / SkillHub / ModelScope / Skills.sh / GitHub>

## 许可

- SPDX 标识：<MIT / Apache-2.0 / ...>
- 许可证据状态：
  - `verified_file`：复制了独立 LICENSE/COPYING 文件；或
  - `frontmatter_declared`：仅在 SKILL.md frontmatter 声明宽松许可，上游没有独立 LICENSE 文件；不得伪造 LICENSE 文件。
- 依据：<一句话说明证据位置>
- `licenses/`：保留原 LICENSE/NOTICE 或声明说明。

## 门禁

| 门禁 | 结果 |
|---|---|
| spec_valid | pass |
| license_clear | pass |
| security_pass | pass |
| static_quality_pass | pass |

> 只有四门禁通过、`archived=false` 且许可证允许再分发的 Skill 才进入 `skills/open-source/`。本阶段不做最终质量评分、Bench 或候选代码执行。
