# 兼容 / 待核验（暂不发布源码）

这里列出主题相关但暂时没有进入公开源码目录的来源。不要求上游改规范，也不绕过硬门禁；只展示元数据和上游链接。

| 名称/仓库 | 状态 | 原因 | 上游 |
|---|---|---|---|
| Courseware Slide Design（课件 PPT 设计系统） (`jiangding9/courseware-skill`) | needs_spec | SKILL.md 缺少 YAML frontmatter；只保留场景/来源链接，不发布源码。 | <https://github.com/jiangding9/courseware-skill> |
| DeepTutor - AI-Powered Personalized Tutoring System (`ndpvt-web/deeptutor-claude-skill`) | needs_spec | SKILL.md 缺少 YAML frontmatter；只保留场景/来源链接，不发布源码。 | <https://github.com/ndpvt-web/deeptutor-claude-skill> |
| education-agent-skills (`GarethManning/education-agent-skills`) | license_restricted | CC BY-SA 4.0，仅作参考来源，未放行、不发布源码。 | <https://github.com/GarethManning/education-agent-skills> |

## 口径说明

- ModelScope：按公开目录扫描（89658/89673，0.999833）后本地按下载量排序，覆盖 15 条未归入分类的条目未计入；该榜为计算榜。
- GarethManning/education-agent-skills 为 CC BY-SA 4.0，本轮仅作参考来源，不发布源码。
- 观察池：1994 个身份（4 平台 Top-500 2000 条 + 教育定向 100 条），仅展示来源元数据。
- 全平台总榜：1904 个严格身份（2 平台 73、3 平台 7、4 平台 0）。
- GitHub 热榜：236 个仓库、1063 个已分类 Skill；只纳入仓库级或逐 Skill 宽松许可、有效 SKILL.md、非 archived/fork 的活跃仓库，按仓库 star、权威、更新和技能覆盖排序。
- 分类体系：12 个领域，教育保留 10 主类，通用科研 9 子类；不设 general 领域。
- 历史趋势：4 个真实每日快照；当前日新上榜 5、下榜 3、上升 615、下降 1053。
- frontmatter-only 许可单独标记为 'frontmatter_declared'；详见 docs/license-policy.md。

> 待核验不是质量结论；只是公开源码/版权边界的保守处理。全平台观察池在 `catalog/observed.json`，不等于这里的待核验清单，也不等于候选。
