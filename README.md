# 网络工程实验作品集

个人网络工程实践项目。所有实验均在模拟环境中完成，地址、用户和 ISP 均为虚构，不包含任何真实网络配置或数据。

## 项目

### P1 · 企业园区网设计与 Packet Tracer 实验

模拟一家约 300 人企业的总部园区：两栋办公楼和一个机房，双 ISP 接入。设计重点是在有限的设备规模内实现核心/出口冗余、业务分区隔离和可验证的访问控制。

| 设计要点 | 内容 |
|---|---|
| 架构 | 双核心 + 4 台接入（全部双上联）+ 2 台出口 + 2 台模拟 ISP |
| 交换 | 7 个 VLAN、802.1Q Trunk、Rapid-PVST 主/备根桥 |
| 网关与路由 | HSRP、OSPF Area 0、eBGP 双 ISP 主备、OSPF 默认路由注入 |
| 出口 | NAT/PAT、DMZ Web 静态端口映射 |
| 服务 | DHCP relay、内部服务器区、DMZ |
| 安全 | 访客/销售/DMZ ACL、VTY ACL、SSH、port-security |
| 验证 | 主核心故障、主 ISP 故障、单上联故障、管理面隔离等测试计划 |

**当前状态**：需求分析与架构设计已完成；Packet Tracer 物理拓扑已搭建（21 台设备、26 条链路）；设备配置与验证测试进行中。

**文档与文件**

- [项目说明（场景、设计目标与验收标准）](projects/p1-campus/README.md)
- [详细设计文档（拓扑、VLAN/IP、路由、安全、测试计划）](projects/p1-campus/design/design.md)
- [逻辑拓扑图](projects/p1-campus/design/topology.png)
- [Packet Tracer 拓扑截图](projects/p1-campus/design/topology-pt.png)
- [Packet Tracer 实验文件](projects/p1-campus/p1-campus.pkt)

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
3. 用 Cisco Packet Tracer 打开 [p1-campus.pkt](projects/p1-campus/p1-campus.pkt)。当前文件包含物理拓扑；设备配置、测试记录与验收报告将随实施进度补充到仓库。

## 后续计划

- 完成交换机基础配置、VLAN/Trunk、STP 与接入端口安全配置
- 完成 HSRP、OSPF、双出口 eBGP/NAT、DHCP relay 与管理面配置
- 执行设计文档 §7 的故障切换与隔离测试，补充测试记录
- 整理配置清单与验收报告

## 说明

- 实验在 Packet Tracer 模拟环境中进行，内部地址使用 RFC1918 私网段，外部链路使用 RFC5737 文档地址段；ISP 侧用 Loopback 地址模拟互联网端点。
- 设备口令均为实验口令（`Lab@123`），不适用于生产环境。
- 本仓库用于网络工程学习和实践记录。
