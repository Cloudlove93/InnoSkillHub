# 抓取信号榜与权重口径

**这是抓取/发现排序，不是质量分。** 本阶段没有运行 LLM rubric、Bench、judge 或最终质量评分。权重配置在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 即可重建。

## 当前权重

| 分量 | 权重 | 含义 |
|---|---:|---|
| education_fit | 0.45 | 教育/教师匹配：主类、教师受众、是否 also_general、课件输出格式与可编辑性 |
| source_authority | 0.15 | 来源权威：official_org / benchmark_author / known_maintainer / community |
| freshness | 0.15 | 更新新鲜度：1 - 更新天数 / 当前层级更新窗口；窄领域教师/PPT 专项可放宽到 365 天 |
| gate_strength | 0.10 | 门禁完整度：spec、license、security、static 全通过；部分 SkillSpector caveat 略降权 |
| repo_signal | 0.05 | 仓库级信号：log10(1+repo_stars)/5，只代表仓库，不代表单 Skill 热度 |
| skill_popularity | 0.10 | 平台 Skill 热度：ClawHub/SkillHub/ModelScope/Skills.sh 的下载或安装量按 log 归一化；没有平台指标时不参与该分量 |

计算规则：缺失的分量不参与，按剩余权重重新归一化；最后四舍五入到 4 位。这样不会因为某个平台没有下载量就把 Skill 直接判低。

## 为什么这样设计

- **教育/教师匹配 45%**：这是教育库，优先教师真正要用的课件、教案、测评和辅导；通用编程/高星通用 PPT 不应压过教师专项。课件里原生可编辑 PPTX 优先于 HTML 或图片式输出。
- **来源权威 15%**：官方/基准作者、已知维护者、社区分开；高权威也不能跳过许可、安全和规范门禁。
- **新鲜度 15%**：默认 120 天，稳定/精选 180 天，T1 可到 365 天；教师/PPT 窄领域 T3/T4 专项按 365 天窗口保留，只影响抓取信号，不代替许可/安全检查。
- **门禁完整度 10%**：spec、license、security、static 全过才进入公开候选；SkillSpector partial caveat 的候选稍微降权。
- **仓库信号 5%**：只使用仓库 star 的对数，不把它当单 Skill 的下载量。
- **平台热度 10%**：只使用 ClawHub/SkillHub/ModelScope/Skills.sh 的平台下载/安装量，缺失时跳过该分量。

## 口径与限制

- **ModelScope**：没有官方下载量榜；本目录使用公开目录扫描（当前 `89,612/89,626`，99.98%）后本地按下载量计算，不是官方热门榜，14 条无分类项未覆盖。
- **同一 Skill 跨平台**：保留各自的平台指标；不把镜像热度、monorepo 整仓 star 和单 Skill 下载量混成一个数字。
- **三类内容**：第一类只展示场景，第二类仅展示有权再分发的源码，第三类展示开源来源和原许可；`signal_score` 不改变版权/许可归属。
- **质量评估**：以后如果要做 Bench/人工质量评估，会新增独立字段和单独报告，不复用本榜的 `signal_score` 冒充质量分。

当前 Top 10：

1. [k12-lesson-prep](../skills/open-source/lesson_design/k12-lesson-prep/README.md) — `0.971`
2. [k12-check-for-understanding](../skills/open-source/lesson_design/k12-check-for-understanding/README.md) — `0.960`
3. [pptx](../skills/open-source/courseware/pptx/README.md) — `0.913`
4. [assessment-architect](../skills/open-source/assessment/assessment-architect/README.md) — `0.872`
5. [lab-forge](../skills/open-source/assessment/lab-forge/README.md) — `0.872`
6. [student-mentor](../skills/open-source/grading/student-mentor/README.md) — `0.872`
7. [deck-template-retouch](../skills/open-source/courseware/deck-template-retouch/README.md) — `0.846`
8. [textbook-to-courseware](../skills/open-source/courseware/textbook-to-courseware/README.md) — `0.846`
9. [pptx-generator](../skills/open-source/courseware/pptx-generator/README.md) — `0.826`
10. [academic-correspondence](../skills/open-source/communication_admin/academic-correspondence/README.md) — `0.825`
