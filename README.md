# 网络工程实验作品集

个人网络工程实践项目。所有实验均在模拟环境中完成，地址、用户和 ISP 均为虚构，不包含任何真实网络配置或数据。

## 项目

### P1 · 企业园区网设计与 Packet Tracer 实验

模拟一家约 300 人企业的总部园区：两栋办公楼和一个机房，双 ISP 接入。设计重点是在有限的设备规模内实现核心/出口冗余、业务分区隔离和可验证的访问控制。

| 设计要点 | 内容 |
|---|---|
| 架构 | 双核心 + 4 台接入（全部双上联）+ 2 台出口 + 2 台模拟 ISP |
| 交换 | 7 个 VLAN、802.1Q Trunk、Rapid-PVST 主/备根桥 |
| 网关与路由 | HSRP、OSPF Area 0、双 ISP 主备（OSPF 默认路由注入 + 核心浮动静态备份） |
| 出口 | NAT/PAT、DMZ Web 静态端口映射 |
| 服务 | DHCP relay、内部服务器区、DMZ |
| 安全 | 访客/销售/DMZ ACL、VTY ACL、SSH、port-security |
| 验证 | 已执行 T0–T8 功能验收：DHCP、ACL、DMZ Web、主核心/主 ISP/单上联故障、管理面隔离、端口安全 |

**当前状态**：Packet Tracer 拓扑、设备配置和 T0–T8 功能验收已完成（T4–T6 的精确恢复时间未计量）；验收报告与测试记录已补充。

**文档与文件**

- [项目说明（场景、设计目标与验收标准）](projects/p1-campus/README.md)
- [详细设计文档（拓扑、VLAN/IP、路由、安全、测试计划）](projects/p1-campus/design/design.md)
- [逻辑拓扑图](projects/p1-campus/design/topology.png)
- [Packet Tracer 拓扑截图](projects/p1-campus/design/topology-pt.png)
- [Packet Tracer 实验文件](projects/p1-campus/p1-campus.pkt)
- [验收报告](projects/p1-campus/ACCEPTANCE-REPORT.md)
- [验收测试记录与证据](projects/p1-campus/tests/test-record.md)

![逻辑拓扑](projects/p1-campus/design/topology.png)

## 仓库结构

```text
.
└─ projects/
   └─ p1-campus/
      ├─ README.md              项目说明
      ├─ p1-campus.pkt          Packet Tracer 实验文件
      └─ design/
         ├─ design.md           详细设计文档
         ├─ topology.png        逻辑拓扑图
         ├─ topology-pt.png     Packet Tracer 拓扑截图
         └─ make_topology.py    逻辑拓扑生成脚本
```

## 查看方式

1. 先读 [详细设计文档](projects/p1-campus/design/design.md)，了解 VLAN/IP 规划、网关与路由设计、访问控制策略和测试计划。
2. 对照 [逻辑拓扑图](projects/p1-campus/design/topology.png) 与 [Packet Tracer 拓扑截图](projects/p1-campus/design/topology-pt.png) 查看连接关系。
3. 用 Cisco Packet Tracer 打开 [p1-campus.pkt](projects/p1-campus/p1-campus.pkt)，对照 [验收报告](projects/p1-campus/ACCEPTANCE-REPORT.md) 与 [测试记录](projects/p1-campus/tests/test-record.md) 查看已完成的配置与验证。

## 后续计划

- 导出各设备 `show running-config` 文本到 `projects/p1-campus/configs/`
- 如需精确故障恢复时间，可在支持持续 ping 的环境或用手动秒表补充 T4–T6 的时间数据

## 说明

- 实验在 Packet Tracer 模拟环境中进行，内部地址使用 RFC1918 私网段，外部链路使用 RFC5737 文档地址段；ISP 侧用 Loopback 地址模拟互联网端点。
- 实验环境口令：enable / 配置模式口令为 `lab123`；SSH 本地用户为 `admin / Lab@123`。均为实验专用口令，不适用于生产环境。
- 本仓库用于网络工程学习和实践记录。
