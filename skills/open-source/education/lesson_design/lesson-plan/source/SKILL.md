---
name: lesson-plan
slug: lesson-plan
version: 1.0.0
displayName: 教案设计
summary: 从可观察目标开始，按注意力曲线排四段结构，写出教师动作、学生反应与检测题，产出能直接走进课堂的教案。
description: Designs a lesson plan that a teacher can walk into class with, instead of a topic outline. It starts from what students should be able to do by the end, sequences activities against how attention actually decays, writes the teacher moves and expected student responses for each phase, and builds in checks that reveal whether the objective was reached. Use when the user asks 教案、写教案、教学设计、备课、课时设计、教学目标、重难点、课堂导入、新授、巩固练习、课堂小结、板书设计、作业布置、学情分析、教学过程、教学环节、课堂活动、小组合作、提问设计、时间分配、公开课教案、试讲、说课、微课设计、单元设计、课程标准、核心素养、教学反思、教案模板、一节课怎么设计、45分钟怎么安排、导入怎么设计、怎么设计提问、课堂互动设计、分层教学、学困生、当堂检测, or says lesson plan, teaching plan, design a lesson, unit plan, learning objectives, key and difficult points, lesson opening, warm up, guided practice, closure, board design, homework design, student analysis, instructional sequence, classroom activity, group work, questioning techniques, time allocation, demo lesson, micro lesson, standards alignment, reflection, differentiate instruction, formative check.
license: MIT
allowed-tools: Read, Write
tags: [教案, 教学设计, 备课, 教学目标, 课堂导入, 教学环节, 提问设计, 公开课, 微课, 核心素养]
---

# Lesson Plan

产出一份**能直接走进课堂**的教案，而不是一份知识点提纲。

教案和提纲的差别在于：提纲写的是「要讲什么」，教案写的是「**学生要能做什么、你怎么知道他们做到了**」。
所以流程从**目标动词**开始，而不是从内容开始。

## 何时使用

- 给一个课题写完整教案 → 走完整流程
- 公开课 / 试讲 / 说课 → 走完整流程，并额外写「设计意图」段（评委会问）
- 只要某个环节（导入、提问、板书）→ 走单环节分支，但仍要先确认目标
- 单元整体设计 → 走「单元」分支，先拆课时再逐课时设计

## 工作流

### 第 1 步：把目标写成可观察的行为

目标不能用「了解」「掌握」「理解」—— 这些无法判断达成与否。
改用**可观察动词**：

| 模糊 | 可观察 |
|---|---|
| 理解分数 | 能用图形表示 3/4 并说出它表示的含义 |
| 掌握议论文 | 能从给定材料中找出论点与两条论据 |
| 了解光合作用 | 能写出反应式并说明其中物质与能量的变化 |

**判据**：目标写成后，能否设计一道题检测它？设计不出，说明目标还不够具体。

### 第 2 步：定重难点（两条就够了）

- **重点** —— 本课核心，不掌握会影响后续学习
- **难点** —— 学生**最容易卡住**的地方（是学生的问题，不是知识难度）

⚠️ 常见错误：把「重点」写三条、「难点」写三条。重难点超过两条说明本课装不下了，应该拆分课时。

### 第 3 步：按注意力曲线排环节

一节课的注意力不是平的。按 `references/lesson-structure.md` 的四段排布：

1. **导入（约 5 分钟）** —— 制造认知冲突或联系旧知，目标是把学生拉进来
2. **新授（约 15~20 分钟）** —— 注意力最集中的时段，放最核心的内容
3. **练习（约 10~15 分钟）** —— 注意力下降，改用活动/练习维持
4. **小结与检测（约 5 分钟）** —— 收口，检测目标达成

**每个环节都要写三件事**：教师的动作、学生的预期反应、时间。
只写「教师讲解 XX」的教案是没法上的。

### 第 4 步：写检测（这一步最常被跳过）

在教案末尾必须有：

1. **当堂检测题** —— 1~3 道，直接对应第 1 步的目标
2. **判断标准** —— 做到什么程度算达成
3. **分支预案** —— 多数人没达成时，下节课怎么补

### 第 5 步：板书与作业

- **板书** —— 画出结构（不是抄提纲），要体现知识间的关系
- **作业** —— 分两层：必做（巩固）+ 选做（拓展），总量要估时

## 硬约束

- 目标必须是**可观察的行为**，不用「了解/掌握/理解」这类无法检测的动词
- 重难点各不超过 2 条
- 每个环节必须有**学生预期反应**，不能只有教师动作
- 必须有当堂检测与判断标准
- 不替用户编造学情 —— 学情不明时写出假设并标「待确认」
- 涉及具体教材版本、课时长度时，先确认再写

## References

- `references/lesson-structure.md` —— 四段结构的判据、时间分配与常见失误
- `references/questioning-and-checks.md` —— 提问怎么设计、检测怎么出题
