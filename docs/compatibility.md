# 兼容 / 待核验（暂不发布源码）

这里列出**主题相关但暂时没有进入公开源码目录**的来源。我们不要求上游改规范，也不绕过许可、规范和岗位门禁；只展示元数据和上游链接，等补全后再入正式目录。

| 名称/仓库 | 状态 | 原因 | 上游 |
|---|---|---|---|
| PPT Generator Pro - Claude Code Skill (`op7418/NanoBanana-PPT-Skills`) | needs_spec | SKILL.md 缺少 YAML frontmatter；只保留场景/来源链接，不发布源码。 | <https://github.com/op7418/NanoBanana-PPT-Skills> |
| Courseware Slide Design（课件 PPT 设计系统） (`jiangding9/courseware-skill`) | needs_spec | SKILL.md 缺少 YAML frontmatter；只保留场景/来源链接，不发布源码。 | <https://github.com/jiangding9/courseware-skill> |
| DeepTutor - AI-Powered Personalized Tutoring System (`ndpvt-web/deeptutor-claude-skill`) | needs_spec | SKILL.md 缺少 YAML frontmatter；只保留场景/来源链接，不发布源码。 | <https://github.com/ndpvt-web/deeptutor-claude-skill> |
| 小学数学备课 (`gooqijun/primary-math-lesson-plans-skill`) | license_and_spec_failed | 许可门禁失败：无明确兼容许可，PPTX/DOCX 附件许可范围未知；规范门禁失败：中文名不符合 skill-validator 小写 kebab-case | <https://github.com/gooqijun/primary-math-lesson-plans-skill/tree/b5eab1ea624b9400a18f291593043fd96afc18c2> |
| presentation-skill (`siril9/presentation-skill`) | gate_failed | 源/安全/静态门禁未通过，未进入公开源码目录。 | <https://github.com/siril9/presentation-skill/tree/efd899c5ddf866af2ce0001c4c9340af775d4d55> |
| education-agent-skills (`GarethManning/education-agent-skills`) | license_restricted | CC BY-SA 4.0，仅作参考来源，未放行、不发布源码。 | <https://github.com/GarethManning/education-agent-skills> |

## 口径说明

- ModelScope：无官方下载量榜；本目录按公开目录扫描（89612/89626，0.999844）本地计算下载排序，未覆盖 14 条无分类项，不是官方榜。
- GarethManning/education-agent-skills：CC BY-SA 4.0，仅参考，不发布源码。

当前说明：

- `jiangding9/courseware-skill`：缺少 YAML frontmatter，保留为 `needs_spec`；不发布源码。
- `op7418/NanoBanana-PPT-Skills`：缺少 YAML frontmatter，且属于图片/视频 PPT 路线；保留为 `needs_spec`，不冒充可编辑 PPTX。
- `gooqijun/primary-math-lesson-plans-skill`：中文名 `小学数学备课` 不符合 skill-validator 小写 kebab-case，且 PPTX/DOCX 附件许可范围不清楚；没有为了保留它绕过硬门禁。
- `GarethManning/education-agent-skills`：CC BY-SA 4.0，仅参考，不发布源码。

> 待核验不是质量结论，也不是“不能用”；只是本仓库在公开源码/版权边界上采取的保守做法。
