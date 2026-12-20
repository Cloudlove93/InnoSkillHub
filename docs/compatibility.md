# 兼容 / 待核验（暂不发布源码）

这里列出主题相关但暂时没有进入公开源码目录的来源。不要求上游改规范，也不绕过硬门禁；只展示元数据和上游链接。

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
- 观察池：475 个身份（400 条 4 平台 Top-100 + 100 条教育定向）只展示元数据/来源，不发布源码，也未跑源码门禁。
- 跨平台：严格按 repo+path/slug、repo+同名、同发布者+slug、平台原生 ID 聚合；不按同名单独合并。全平台总榜 2 平台 13 个、3 平台 4 个、4 平台 0 个。
- 历史趋势：3 个真实每日快照；当前日新上榜 3、下榜 3、上升 83、下降 57。
- frontmatter-only 许可单独标记为 'frontmatter_declared'，不伪装成已复制独立 LICENSE 文件；详见 docs/license-policy.md。

> 待核验不是质量结论；只是公开源码/版权边界的保守处理。全平台观察池在 `catalog/observed.json`，不等于这里的待核验清单，也不等于候选。
