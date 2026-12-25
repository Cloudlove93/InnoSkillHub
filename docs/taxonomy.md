# 分类体系（12 个领域）

本分类用于 InnoSkillHub 的发现、分榜和导航。每个 Skill 只归属一个主领域；主领域看**主导交付物或主要使用场景**，跨领域能力只打 `also_general` 标签，不设 `general` 领域或通用 lane。

## 设计规则

- **教育 10 主类**：课件、教案、测评、批改、辅导、讲义、学情图表、家校教务、教研、教学平台集成；按主导交付物唯一归类，不设 `general` 子类。
- **通用科研独立**：文献、论文阅读、实验设计、科研写作、引用管理、审稿、科研数据、科研项目、其他；教育科研留在教育 `research_teaching`。
- **新增专业领域**：金融与法务、工程与制造、生活与健康各自独立，不再塞进商业/办公或一个笼统的通用桶。
- **拿不准不硬塞**：证据不足保持 `unsorted`；页面和 JSON 都保留该状态。
- **主榜不使用仓库 star**：平台榜看跨平台、名次、平台热度和更新；GitHub 榜单独使用仓库级 star、机构权威、更新和技能覆盖。

## 领域分组

| 场景组 | 领域 | 观察池 | 全平台总榜 | 子类数 |
|---|---|---:|---:|---:|
| 学习与科研 | **教育** (`education`) | 107 | 50 | 10 |
| 学习与科研 | **科研** (`research`) | 81 | 74 | 9 |
| 工作与研发 | **办公** (`office`) | 251 | 238 | 8 |
| 工作与研发 | **研发 / 软件** (`software`) | 255 | 254 | 6 |
| 工作与研发 | **数据与 AI** (`data_ai`) | 59 | 54 | 7 |
| 工作与研发 | **智能体与工具** (`agent_tools`) | 291 | 289 | 5 |
| 内容与商业 | **创意与媒体** (`creative`) | 245 | 245 | 6 |
| 内容与商业 | **商业与运营** (`business`) | 133 | 133 | 6 |
| 内容与商业 | **金融与法务** (`finance_legal`) | 82 | 81 | 5 |
| 专业与生活 | **安全与合规** (`security`) | 38 | 38 | 5 |
| 专业与生活 | **工程与制造** (`engineering`) | 6 | 6 | 5 |
| 专业与生活 | **生活与健康** (`lifestyle`) | 34 | 34 | 7 |

## 各领域与子类

### 教育 (`education`)

教师教学、课程、测评、辅导和学校场景；下设 10 个教育主类，不设 general 子类。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `courseware` | 课件 / PPT | 11 |
| `lesson_design` | 教案与教学设计 | 13 |
| `assessment` | 出题 / 作业 / 测评 | 10 |
| `grading` | 批改与反馈 | 11 |
| `tutoring` | 辅导与答疑 | 33 |
| `document` | 文档与讲义 | 2 |
| `data_visual` | 成绩 / 学情数据与图表 | 3 |
| `communication_admin` | 家校沟通与教务 | 12 |
| `research_teaching` | 教研与教育科研 | 4 |
| `tools_integration` | 教学工具与平台集成 | 8 |

### 科研 (`research`)

面向科研人员的文献、阅读、实验、写作、引用、审稿、数据和项目管理。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `literature_review` | 文献检索与综述 | 11 |
| `paper_reading` | 论文阅读与解析 | 7 |
| `experiment_design` | 实验设计与方法 | 1 |
| `scientific_writing` | 科研写作与投稿 | 15 |
| `citation_management` | 引用与文献管理 | 12 |
| `peer_review` | 同行评审与审稿 | 2 |
| `research_data` | 科研数据、复现与计算 | 1 |
| `research_projects` | 科研项目、专利与成果管理 | 30 |
| `other` | 其他科研 | 2 |

### 办公 (`office`)

通用文档、表格、演示、PDF、邮件日历、项目协作和办公自动化。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `documents` | 文档 / Word | 71 |
| `spreadsheets` | 表格 / Excel | 24 |
| `presentations` | 演示 / PPT | 46 |
| `pdf_ocr` | PDF / OCR | 13 |
| `email_calendar_meetings` | 邮件 / 日历 / 会议 | 49 |
| `project_admin` | 项目 / 知识库 / 文件管理 | 35 |
| `office_automation` | 办公自动化与套件集成 | 11 |
| `other` | 其他办公 | 2 |

### 研发 / 软件 (`software`)

代码、调试测试、代码审查、DevOps/云和架构设计。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `coding` | 代码生成与编辑 | 76 |
| `debugging_testing` | 调试与测试 | 14 |
| `code_review` | 代码审查与重构 | 10 |
| `devops_cloud` | DevOps / 云 / 部署 | 112 |
| `architecture_design` | 架构 / 系统 / 数据库设计 | 24 |
| `other` | 其他软件 | 19 |

### 数据与 AI (`data_ai`)

数据分析、可视化、机器学习、LLM/智能体、评测与数据库。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `data_analysis` | 数据分析与指标 | 15 |
| `data_visualization` | 数据可视化与看板 | 10 |
| `machine_learning` | 机器学习与模型训练 | 5 |
| `llm_agents` | LLM / 提示词 / 智能体框架 | 15 |
| `evaluation` | 评测 / Benchmark | 7 |
| `databases` | 数据库与 SQL | 2 |
| `other` | 其他数据与 AI | 5 |

### 创意与媒体 (`creative`)

图像、视频、音频、视觉/UI 设计、写作润色和媒体处理。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `image_generation` | 图像生成与编辑 | 14 |
| `video_audio` | 视频 / 音频 / 动画 | 135 |
| `design_visual` | 视觉 / UI 设计 | 46 |
| `writing_copy` | 文案 / 写作 / 润色 | 31 |
| `media_processing` | 媒体处理与转写 | 2 |
| `other` | 其他创意 | 17 |

### 商业与运营 (`business`)

营销增长、销售 CRM、客服、招投标采购和运营人事。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `marketing_growth` | 营销 / 增长 / 社媒 | 47 |
| `sales_crm` | 销售 / CRM | 9 |
| `bidding_procurement` | 招投标 / 采购 / 商机 | 47 |
| `customer_support` | 客服与支持 | 9 |
| `operations_hr` | 运营 / 人事 / 行政 | 13 |
| `other` | 其他商业 | 8 |

### 金融与法务 (`finance_legal`)

证券量化、财务会计、合同法律、电子印章与存证等专业场景。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `markets_finance` | 股票 / 量化 / 金融数据 | 54 |
| `accounting_invoicing` | 财务 / 会计 / 发票 | 8 |
| `legal_contracts` | 法律 / 合同 / 诉讼 | 15 |
| `ip_seals_evidence` | 知识产权 / 印章 / 存证 | 2 |
| `other` | 其他金融与法务 | 3 |

### 安全与合规 (`security`)

应用安全、漏洞扫描、监控应急、合规隐私与凭证管理。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `appsec_audit` | 应用安全 / 代码审计 | 10 |
| `vulnerability_scan` | 漏洞 / 安全扫描 | 9 |
| `monitoring_incident` | 监控 / 应急响应 | 0 |
| `compliance_privacy` | 合规 / 隐私 / 凭证 | 11 |
| `other` | 其他安全 | 8 |

### 智能体与工具 (`agent_tools`)

Skill 发现/创建/记忆、浏览器搜索、自动化连接器、通讯与个人工具。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `skill_meta` | Skill 发现 / 创建 / 记忆 | 63 |
| `browser_search` | 浏览器 / 搜索 | 147 |
| `automation_integration` | 自动化 / 连接器 / 工作流 | 63 |
| `communication` | 通讯 / 消息 / 电话 | 11 |
| `other` | 其他智能体工具 | 7 |

### 工程与制造 (`engineering`)

过程安全、可靠性与维护、产品核验、制造与工业自动化。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `process_safety` | 过程安全 / HAZOP | 0 |
| `reliability_maintenance` | 可靠性与维护 / RCM | 0 |
| `product_quality` | 产品与质量核验 | 3 |
| `industrial_automation` | 制造与工业自动化 | 2 |
| `other` | 其他工程 | 1 |

### 生活与健康 (`lifestyle`)

育儿家庭、健康睡眠、消费防骗、家居天气、出行与文化日常。

| 子类 | 中文 | 观察池 |
|---|---|---:|
| `parenting_family` | 育儿 / 家庭 | 7 |
| `health_wellness` | 健康 / 睡眠 / 饮食 | 4 |
| `consumer_safety` | 消费防骗 / 权益 | 3 |
| `home_living` | 家居 / 智能家居 / 天气 | 5 |
| `travel_local` | 出行 / 地图 / 旅行 | 10 |
| `leisure_culture` | 文化 / 娱乐 | 4 |
| `other` | 其他生活服务 | 1 |

待分类：**411** 个（20.62%）。
