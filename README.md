# NetOps Portfolio · 从零到可投递

> **目标**：2027 年 1 月上旬投出第一版简历（网络工程 / NetDevOps / 运维 / AIOps 实习），2–3 月春招前完成增强版。
>
> **模式**：你动手，我评审。每个任务卡是一关，证据是通关凭证。

## 当前启动信息

- 学员基础：CCNA 课程已学完，正在刷题备考；Python 零基础；已有 Packet Tracer；每周可投入 15 小时以上。
- 本机环境：Windows 11 家庭版 / Ryzen 7 8845HS / 16GB RAM；Git、Python、WSL2、Docker 尚未安装。
- 协作方式：每完成一张任务卡，回我 **“Mxx 完成”** + 证据路径，我评审通过后再放行下一关。

## 三条规则

1. 遇到问题先自己定位 **10–15 分钟**，再提问。提问带齐：目标、已执行的命令、完整输出、已尝试过什么、卡在哪。
2. 每条关键配置都要能解释“**不配会怎样**”。不复制自己不理解的配置。
3. 每关都要留证据（截图 / `show` 输出 / 抓包 / 测试记录），更新 `PROGRESS.md`，并做一次 git commit。

## 三周冲刺路线（会按你的真实进度调整）

| 阶段 | 日期 | 主线 | 里程碑 |
|---|---|---|---|
| 0 | 今天–12/24 | M00 环境 + M01 设计 + P1 基础交换路由 | 设计文档定稿、拓扑与 PT 配置 v1 |
| 1 | 12/25–12/31 | P1 双出口/NAT/ACL/安全/测试/文档 + Python 基础 | 完成 P1 验收并推上 GitHub |
| 2 | 1/1–1/7 | P2 自动化 MVP + AI Copilot MVP + 演示视频 + 简历 | **1/8 投出第一版** |
| 3 | 1/8–2 月 | AIOps/安全审计等增强 + 面试准备 | 春招增强版 |

## 项目规划

| 项目 | 内容 | 定位 |
|---|---|---|
| **P1 企业园区网** | 双核心/双出口/双上联、VLAN/STP/HSRP/OSPF/BGP/NAT/DHCP relay/ACL，PT 实验与测试 | 必做，网络基本功 |
| **P2 NetDevOps 自动化 + AI** | Python + Netmiko + Jinja2 做配置备份、合规审计、批量配置；接入 LLM + RAG 做排障问答与变更预检；NetBox/Ansible/Batfish 按进度取舍 | 拉开差距 |
| **P3 AIOps 可观测性** | SNMP/NetFlow/syslog + 监控告警 + 异常检测/LLM 根因摘要 | 后置增强 |

> Python 零基础不用慌：从 W1 开始每天 30–45 分钟，练习直接嵌在任务卡里；W2 才进入网络库和真实设备（容器实验室）。
> 每个阶段结束我们会复盘一次，砍掉来不及的内容，保证 1 月初有东西可投。

## 目录结构

```text
netops-portfolio/
├─ README.md                  本文件
├─ PROGRESS.md                进度看板（每关更新）
├─ missions/                  任务卡（M00、M01...）
├─ projects/
│  └─ p1-campus/
│     ├─ README.md            P1 场景与硬性要求
│     ├─ design/              设计文档 + 拓扑图
│     ├─ configs/             设备配置
│     ├─ tests/               测试记录
│     └─ docs/                验收报告、SOP 等
├─ evidence/                  环境与过程证据
└─ notes/                     你的学习笔记
```

## 工具清单

| 工具 | 用途 | 状态 |
|---|---|---|
| Packet Tracer | P1 园区网 | 已有 |
| Git + GitHub | 版本管理、作品集仓库 | 待装（M00） |
| Python 3.12 + VS Code | 自动化、AI | 待装（M00） |
| WSL2 + Docker Desktop | 后续容器实验室 | 待装（M00，可稍后） |
| Ollama/Qwen 或 DeepSeek API | W3 AI 部分 | 后置 |

## Git 约定

- 仓库：`netops-portfolio`（公开，作为作品集链接）
- commit 示例：`chore(env): complete M00`、`design(p1): add design v0.1`、`feat(p1): trunk/stp configs`、`test(p1): failover test records`
- 只提交实验用的假密码、假地址；**不要提交**真实密钥、真实公网信息、`.env` 文件。

## 第一关从哪开始

同时打开：

1. [M00 环境准备](missions/M00-setup.md)
2. [M01 需求分析与设计](missions/M01-design.md)
3. [P1 场景与硬性要求](projects/p1-campus/README.md)

建议：先花 15 分钟读完 P1 需求，再开始设计；安装工具可以穿插在等待或休息时做。
