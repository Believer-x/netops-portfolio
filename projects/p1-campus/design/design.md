# P1 企业园区网 · 设计文档

> 作者：唐海川 ｜ 版本：v0.2 ｜ 日期：2026-12-24
>
> 说明：本版按 Packet Tracer 实际配置修订。双 ISP 主备采用静态默认路由、OSPF 默认路由注入和核心浮动静态默认路由；eBGP 因 PT 不支持相关命令未采用。设备型号与接口以 Packet Tracer 实际版本为准；实测结果在验收测试后回填。

## 1. 需求理解

### 1.1 必须实现（Must）

- 双核心 + 双出口，核心层和出口层无单点；4 台接入交换机全部双上联到两台核心。
- 7 类 VLAN（研发/办公/销售/访客/服务器/DMZ/管理），VLAN 间路由由核心完成。
- 所有用户、服务器、DMZ、管理 VLAN 配置 HSRP 网关冗余；核心之间运行 OSPF；STP 手工指定主/备根桥。
- 双 ISP 主备出口：出口配置指向 ISP 的静态默认路由，EDGE-01 通过 OSPF 注入主用默认路由，核心配置指向 EDGE-02 的浮动静态默认路由作为备份；出口路由器做 NAT/PAT。
- DHCP 服务器位于服务器区，核心配置 DHCP relay；用户和访客自动获取地址，管理终端使用静态地址。
- 访问控制：访客只能访问互联网；销售不能访问服务器区；研发/办公可访问服务器；DMZ 不能主动访问内网；互联网可通过静态端口映射访问 DMZ Web。
- 基础安全：统一命名、设备口令、Banner、SSH（PT 支持时）、管理 VLAN + VTY 访问控制、接入端口 port-security、未使用端口 shutdown。
- 完成测试并留下证据：DHCP、跨 VLAN、策略隔离、主核心故障、主 ISP 故障、单上联故障、管理面隔离、端口安全。

### 1.2 可以砍掉/延后（Could）

- IPv6 双栈、OSPFv3
- 无线 WLC、WPA2-Enterprise
- QoS、语音 VLAN
- NTP/日志集中（PT 能力有限）
- DHCP Snooping、DAI、802.1X/NAC（PT 不支持或不稳定，放到后续真实设备/容器实验）
- 防火墙/状态化安全策略（本阶段用核心 ACL 模拟）
- 第二台 DHCP/DNS 服务器、独立 DMZ 交换机、EtherChannel/LACP
- 管理面独立 OOB 网络

### 1.3 假设与已知限制

- 假设 PT 版本支持 3560-24PS / 2960-24TT / 2911；若没有对应型号，用相近型号并在端口表中更新接口名。
- PT 不支持 eBGP 的 `neighbor ... default-originate`，OSPF 的 `default-information originate` 也不支持 `metric` 参数；因此实际方案为：EDGE-01 的静态默认路由由 OSPF 注入（主路径），核心配置指向 EDGE-02 的浮动静态默认路由（AD 120）作为备份。eBGP 只作为真实 IOS 环境的设计备选，不在本实验配置中。
- PT 支持 SSH 服务端；SSH v2 已启用，VTY 通过 ACL 90 仅允许管理终端登录。
- PT 对 VLAN SVI 上的 `ip access-group` 存在已知显示/持久化问题：`show running-config` 和 `show ip interface` 可能不显示绑定，保存重开文件后也可能需要重新应用；功能验证以实际业务流量为准。
- 外部 Web 访问只通过 ISP-01 侧的一台 EXT-PC 验证；DMZ 主动访问互联网、访客 DNS 解析不在本阶段验收范围。
- 单台 DHCP 服务器、单台 DC 交换机是已接受的单点故障；本阶段“无单点”只针对核心层与出口层。
- T4/T5/T6 的时间目标为初定值，首次实测后回填实际数据。

## 2. 设备清单与命名

### 2.1 命名规则

- 核心交换：`SW-CORE-01/02`
- 接入交换：`SW-ACC-A1/A2`（A 座）、`SW-ACC-B1`（B 座）、`SW-DC-01`（机房）
- 出口路由器：`R-EDGE-01/02`；模拟 ISP：`R-ISP-01/02`
- 终端：`R&D-PC1/2`、`Office-PC1/2`、`Sales-PC1`、`Guest-PC1`、`MGMT-PC`、`EXT-PC`
- 服务器：`SRV-SVC`（DHCP/可选 DNS）、`SRV-FILE`、`SRV-WEB`

地址规划规则：内部使用 `10.10.<VLAN ID>.0/24`，VLAN ID = HSRP group ID；网关虚拟 IP 为每网段的 `.1`；核心物理 SVI 为 `.2`（CORE-01）和 `.3`（CORE-02）。

### 2.2 网络设备

| 设备 | 角色 | PT 型号 | 数量 | 关键设计 |
|---|---|---|---|---|
| SW-CORE-01 / SW-CORE-02 | 三层核心、网关、OSPF、STP 根桥 | 3560-24PS | 2 | CORE-01：HSRP Active + Root Primary；CORE-02：Standby + Root Secondary；管理地址 `10.10.99.2/.3` |
| SW-ACC-A1 | A 座研发接入 | 2960-24TT | 1 | VLAN 10/99；双上联；管理 `10.10.99.11` |
| SW-ACC-A2 | A 座销售 + 访客接入 | 2960-24TT | 1 | VLAN 30/40/99；双上联；管理 `10.10.99.12` |
| SW-ACC-B1 | B 座办公 + 管理终端接入 | 2960-24TT | 1 | VLAN 20/99；双上联；管理 `10.10.99.14` |
| SW-DC-01 | 机房服务器 + DMZ 接入 | 2960-24TT | 1 | VLAN 50/60/99；双上联；管理 `10.10.99.13` |
| R-EDGE-01 | 主出口：静态默认、NAT、DMZ 端口映射 | 2911 | 1 | 双核心接入 + 连 R-ISP-01；管理 Loopback0 `10.10.99.21/32` |
| R-EDGE-02 | 备出口：静态默认、NAT | 2911 | 1 | 双核心接入 + 连 R-ISP-02；管理 Loopback0 `10.10.99.22/32` |
| R-ISP-01 / R-ISP-02 | 模拟 ISP / 互联网端点 | 2911 | 2 | 不计入“网络设备 12 台”；Loopback0 分别为 `8.8.8.8/32`、`9.9.9.9/32` |

**网络设备共 8 台（不含 ISP，符合 ≤12 台要求）；含 ISP 共 10 台。**

### 2.3 终端与服务器

| 设备 | 类型 | VLAN / 地址 | 接入位置 | 说明 |
|---|---|---|---|---|
| R&D-PC1 / R&D-PC2 | PC-PT | VLAN 10，DHCP | SW-ACC-A1 Fa0/1、Fa0/2 | 研发测试终端 |
| Office-PC1 / Office-PC2 | PC-PT | VLAN 20，DHCP | SW-ACC-B1 Fa0/1、Fa0/2 | 办公测试终端 |
| Sales-PC1 | PC-PT | VLAN 30，DHCP | SW-ACC-A2 Fa0/1 | 销售测试终端 |
| Guest-PC1 | PC-PT | VLAN 40，DHCP | SW-ACC-A2 Fa0/2 | 访客测试终端 |
| MGMT-PC | PC-PT | VLAN 99，静态 `10.10.99.10/24` | SW-ACC-B1 Fa0/3 | 唯一管理终端 |
| SRV-SVC | Server-PT | VLAN 50，`10.10.50.10/24` | SW-DC-01 Fa0/1 | DHCP 服务器（DNS 可选） |
| SRV-FILE | Server-PT | VLAN 50，`10.10.50.20/24` | SW-DC-01 Fa0/2 | 内部文件/业务服务器 |
| SRV-WEB | Server-PT | VLAN 60，`10.10.60.10/24` | SW-DC-01 Fa0/3 | DMZ Web（TCP 80） |
| EXT-PC | PC-PT | `198.51.100.65/26`，网关 `198.51.100.126` | R-ISP-01 Gi0/1 | 模拟互联网客户端 |

## 3. 拓扑

![云川科技园区网逻辑拓扑](topology.png)

> 拓扑图由本目录 `make_topology.py` 生成；后续如以 Packet Tracer 实际截图替换，保持设备名与连线关系一致。

### 3.1 逻辑结构

- **核心层**：2 台三层交换机，CORE-01/02 之间 1 条三层互联链路。
- **接入层**：4 台二层交换机，全部双上联到两台核心（2 条 802.1Q Trunk）。
- **出口层**：每台出口路由器同时连接 CORE-01、CORE-02（2 条三层链路），再连接各自 ISP（1 条链路）。
- **服务器/DMZ**：共用 SW-DC-01，以 VLAN 50/60 隔离；DMZ Web 只通过 EDGE-01 对外发布。
- **模拟互联网**：R-ISP-01/02 各自用 Loopback0 模拟互联网端点；ISP-01 侧额外接 EXT-PC 用于验证 DMZ Web。

### 3.2 Trunk 链路（接入 ↔ 核心）

| 链路 | A 端（接入） | B 端（核心） | 类型 | 允许 VLAN（native 1） |
|---|---|---|---|---|
| T1 | SW-ACC-A1 Gi0/1 | SW-CORE-01 Fa0/4 | 802.1Q Trunk | 10, 99 |
| T2 | SW-ACC-A1 Gi0/2 | SW-CORE-02 Fa0/4 | 802.1Q Trunk | 10, 99 |
| T3 | SW-ACC-A2 Gi0/1 | SW-CORE-01 Fa0/5 | 802.1Q Trunk | 30, 40, 99 |
| T4 | SW-ACC-A2 Gi0/2 | SW-CORE-02 Fa0/5 | 802.1Q Trunk | 30, 40, 99 |
| T5 | SW-ACC-B1 Gi0/1 | SW-CORE-01 Fa0/6 | 802.1Q Trunk | 20, 99 |
| T6 | SW-ACC-B1 Gi0/2 | SW-CORE-02 Fa0/6 | 802.1Q Trunk | 20, 99 |
| T7 | SW-DC-01 Gi0/1 | SW-CORE-01 Fa0/7 | 802.1Q Trunk | 50, 60, 99 |
| T8 | SW-DC-01 Gi0/2 | SW-CORE-02 Fa0/7 | 802.1Q Trunk | 50, 60, 99 |

### 3.3 三层互联与外部链路

| 链路 | A 端（设备/接口） | B 端（设备/接口） | 网段 | A 端地址 | B 端地址 | 用途 |
|---|---|---|---|---|---|---|
| L1 | SW-CORE-01 Fa0/1 | SW-CORE-02 Fa0/1 | 10.0.0.0/30 | 10.0.0.1 | 10.0.0.2 | OSPF Area 0 |
| L2 | SW-CORE-01 Fa0/2 | R-EDGE-01 Gi0/0 | 10.0.0.4/30 | 10.0.0.5 | 10.0.0.6 | OSPF Area 0 |
| L3 | SW-CORE-02 Fa0/2 | R-EDGE-01 Gi0/1 | 10.0.0.8/30 | 10.0.0.9 | 10.0.0.10 | OSPF Area 0 |
| L4 | SW-CORE-01 Fa0/3 | R-EDGE-02 Gi0/0 | 10.0.0.12/30 | 10.0.0.13 | 10.0.0.14 | OSPF Area 0 |
| L5 | SW-CORE-02 Fa0/3 | R-EDGE-02 Gi0/1 | 10.0.0.16/30 | 10.0.0.17 | 10.0.0.18 | OSPF Area 0 |
| L6 | R-EDGE-01 Gi0/2 | R-ISP-01 Gi0/0 | 203.0.113.0/30 | 203.0.113.1 | 203.0.113.2 | 主出口（静态默认） |
| L7 | R-EDGE-02 Gi0/2 | R-ISP-02 Gi0/0 | 198.51.100.0/30 | 198.51.100.1 | 198.51.100.2 | 备出口（静态默认） |
| L8 | R-ISP-01 Gi0/1 | EXT-PC Fa0 | 198.51.100.64/26 | 198.51.100.126 | 198.51.100.65 | 外部客户端 |

> 核心路由端口需要 `no switchport` 并配置 IP；出口路由器接口默认是三层口。外部链路地址使用 RFC 5737 文档地址段，仅用于模拟。

### 3.4 终端接入端口

| 端口 | 设备/接口 | 接入交换机端口 | VLAN / 模式 | 安全策略 |
|---|---|---|---|---|
| H1 | R&D-PC1 Fa0 | SW-ACC-A1 Fa0/1 | VLAN 10 Access | port-security、PortFast、BPDU guard |
| H2 | R&D-PC2 Fa0 | SW-ACC-A1 Fa0/2 | VLAN 10 Access | 同上 |
| H3 | Sales-PC1 Fa0 | SW-ACC-A2 Fa0/1 | VLAN 30 Access | 同上 |
| H4 | Guest-PC1 Fa0 | SW-ACC-A2 Fa0/2 | VLAN 40 Access | 同上 |
| H5 | Office-PC1 Fa0 | SW-ACC-B1 Fa0/1 | VLAN 20 Access | 同上 |
| H6 | Office-PC2 Fa0 | SW-ACC-B1 Fa0/2 | VLAN 20 Access | 同上 |
| H7 | MGMT-PC Fa0 | SW-ACC-B1 Fa0/3 | VLAN 99 Access | 同上 |
| H8 | SRV-SVC Fa0 | SW-DC-01 Fa0/1 | VLAN 50 Access | 同上 |
| H9 | SRV-FILE Fa0 | SW-DC-01 Fa0/2 | VLAN 50 Access | 同上 |
| H10 | SRV-WEB Fa0 | SW-DC-01 Fa0/3 | VLAN 60 Access | 同上 |

> 如果使用 PT 自动连线，实际分配的端口可能与本表不同；以配置为准更新本表，保证文档与实际一致。

## 4. VLAN 与 IP 规划

### 4.1 业务与管理网段

HSRP：group ID = VLAN ID；虚拟 IP = 网段 `.1`；CORE-01 物理地址 `.2`、优先级 110；CORE-02 物理地址 `.3`、优先级 100；两者启用 preempt。

| VLAN | 名称 | 网段 | 网关（HSRP VIP） | CORE-01 | CORE-02 | DHCP | 用途 / 说明 |
|---|---|---|---|---|---|---|---|
| 10 | R&D | 10.10.10.0/24 | 10.10.10.1 | 10.10.10.2 | 10.10.10.3 | 是 | 研发 |
| 20 | Office | 10.10.20.0/24 | 10.10.20.1 | 10.10.20.2 | 10.10.20.3 | 是 | 办公/行政 |
| 30 | Sales | 10.10.30.0/24 | 10.10.30.1 | 10.10.30.2 | 10.10.30.3 | 是 | 销售 |
| 40 | Guest | 10.10.40.0/24 | 10.10.40.1 | 10.10.40.2 | 10.10.40.3 | 是 | 访客，仅互联网 |
| 50 | Server | 10.10.50.0/24 | 10.10.50.1 | 10.10.50.2 | 10.10.50.3 | 否 | 内部服务器区 |
| 60 | DMZ | 10.10.60.0/24 | 10.10.60.1 | 10.10.60.2 | 10.10.60.3 | 否 | 对外 Web |
| 99 | MGMT | 10.10.99.0/24 | 10.10.99.1 | 10.10.99.2 | 10.10.99.3 | 否 | 设备管理；仅 MGMT-PC 可登录 |

### 4.2 DHCP 规划

DHCP 服务器：`SRV-SVC`（`10.10.50.10/24`，网关 `10.10.50.1`），在 Packet Tracer 的 Server-PT 中配置 4 个地址池。CORE-01/02 在 VLAN 10/20/30/40 的 SVI 上配置 DHCP relay（`ip helper-address 10.10.50.10`）。

| VLAN | Pool 名 | 起始地址 | 掩码 | 网关 | DNS | 最大用户数 |
|---|---|---|---|---|---|---|
| 10 | RND-POOL | 10.10.10.100 | 255.255.255.0 | 10.10.10.1 | 10.10.50.10 | 100 |
| 20 | OFFICE-POOL | 10.10.20.100 | 255.255.255.0 | 10.10.20.1 | 10.10.50.10 | 100 |
| 30 | SALES-POOL | 10.10.30.100 | 255.255.255.0 | 10.10.30.1 | 10.10.50.10 | 100 |
| 40 | GUEST-POOL | 10.10.40.100 | 255.255.255.0 | 10.10.40.1 | 不配置（0.0.0.0） | 100 |

- 内网 DNS `10.10.50.10` 为可选服务（本阶段验收以 IP 连通性为准）；访客 VLAN 不提供 DNS，后续如需要可在 ISP 侧增加互联网 DNS 服务器。
- 地址池从 `.100` 开始，`.1–.99` 保留给网关、设备和服务器的静态地址。

### 4.3 固定地址

| 设备 | 地址 | 掩码 | 网关 | 备注 |
|---|---|---|---|---|
| SRV-SVC | 10.10.50.10 | /24 | 10.10.50.1 | DHCP（可选 DNS） |
| SRV-FILE | 10.10.50.20 | /24 | 10.10.50.1 | 内部服务器 |
| SRV-WEB | 10.10.60.10 | /24 | 10.10.60.1 | HTTP 服务；DMZ 端口映射目标 |
| MGMT-PC | 10.10.99.10 | /24 | 10.10.99.1 | 唯一管理终端 |
| SW-ACC-A1（VLAN 99） | 10.10.99.11 | /24 | 10.10.99.1 | 管理 SVI |
| SW-ACC-A2（VLAN 99） | 10.10.99.12 | /24 | 10.10.99.1 | 管理 SVI |
| SW-ACC-B1（VLAN 99） | 10.10.99.14 | /24 | 10.10.99.1 | 管理 SVI |
| SW-DC-01（VLAN 99） | 10.10.99.13 | /24 | 10.10.99.1 | 管理 SVI |
| R-EDGE-01 Loopback0 | 10.10.99.21/32 | — | — | 管理 + OSPF router-id |
| R-EDGE-02 Loopback0 | 10.10.99.22/32 | — | — | 管理 + OSPF router-id |
| EXT-PC | 198.51.100.65 | /26 | 198.51.100.126 | 模拟互联网客户端 |
| R-ISP-01 Loopback0 | 8.8.8.8/32 | — | — | 模拟互联网端点 1 |
| R-ISP-02 Loopback0 | 9.9.9.9/32 | — | — | 模拟互联网端点 2 |

> 三层互联网段见 §3.3。两台核心的 OSPF router-id 分别为 `10.10.99.2`、`10.10.99.3`。

## 5. 路由与出口设计

### 5.1 二层与网关冗余

- 所有交换机运行 `rapid-pvst`；VTP 模式为 transparent，VLAN 手动创建。
- CORE-01：所有 VLAN 的 STP 主根桥（`root primary`）；CORE-02：备份根桥（`root secondary`）。
- HSRP：group = VLAN ID；VIP = `.1`；CORE-01 优先级 110（Active），CORE-02 优先级 100（Standby）；两者 `preempt`。
- **STP 根桥与 HSRP Active 都放在 CORE-01**，保证接入层上下行路径一致，避免二层入口在三层出口上出现非对称路径。
- 接入交换机只做二层；管理 SVI 位于 VLAN 99，默认网关为 `10.10.99.1`。
- 接入口：`PortFast` + `BPDU guard`；Trunk 口不启用 PortFast。

### 5.2 OSPF 设计

| 设备 | Router-ID | OSPF 接口（Area 0） | 角色 / 备注 |
|---|---|---|---|
| SW-CORE-01 | 10.10.99.2 | Fa0/1、Fa0/2、Fa0/3 及 VLAN 10/20/30/40/50/60/99 SVI | ABR/ASBR 邻居；用户侧 SVI 设 passive |
| SW-CORE-02 | 10.10.99.3 | Fa0/1、Fa0/2、Fa0/3 及 VLAN 10/20/30/40/50/60/99 SVI | 与 CORE-01 对称；用户侧 SVI 设 passive |
| R-EDGE-01 | 10.10.99.21 | Gi0/0、Gi0/1、Loopback0 | `default-information originate`（不带 metric），注入主用默认路由 |
| R-EDGE-02 | 10.10.99.22 | Gi0/0、Gi0/1、Loopback0 | 不注入 OSPF 默认路由；静态默认指向 ISP-02 |

- 所有 OSPF 接口属于 Area 0；三层互联链路配置为 `point-to-point` 网络类型，因此互联链路上不选举 DR/BDR。
- 核心的用户/服务器/DMZ/管理 SVI 设为 passive，避免向终端发送 OSPF Hello。
- 主用默认路由由 EDGE-01 通过 OSPF 注入；CORE-01/02 还各配置一条指向 EDGE-02 的浮动静态默认路由（AD 120）作为备份。
- EDGE-01/02 的默认路由来自指向各自 ISP 的静态默认路由。`default-information originate` 检查 RIB 中是否存在默认路由；主 ISP 链路失效后 EDGE-01 撤销 OSPF 默认路由，核心的浮动静态路由接管。

### 5.3 双 ISP 主备（静态默认 + 浮动静态备份）

PT 不支持 eBGP 的 `neighbor ... default-originate`，也不支持 OSPF `default-information originate metric` 参数。实际采用如下配置：

| 设备 | 关键配置 | 作用 |
|---|---|---|
| R-EDGE-01 | `ip route 0.0.0.0 0.0.0.0 203.0.113.2`；OSPF 下 `default-information originate` | 主路径：出口自身有静态默认，并向 OSPF 注入默认路由（默认 metric 1） |
| R-EDGE-02 | `ip route 0.0.0.0 0.0.0.0 198.51.100.2`；不注入 OSPF 默认路由 | 备用出口：自身能通过 ISP-02 出网并做 NAT，但不与主用 OSPF 默认竞争 |
| SW-CORE-01 | `ip route 0.0.0.0 0.0.0.0 10.0.0.14 120` | 指向 EDGE-02 的浮动静态默认路由（AD 120） |
| SW-CORE-02 | `ip route 0.0.0.0 0.0.0.0 10.0.0.18 120` | 同上，独立备份 |

- **主路径**：核心通过 OSPF 学到 EDGE-01 的默认路由（管理距离 110），优先于 AD 120 的浮动静态路由。
- **切换**：EDGE-01 的 ISP 接口失效后，其静态默认路由撤销，OSPF 默认路由随之撤销；核心的浮动静态路由生效，流量经 EDGE-02 和 ISP-02 出网。
- **回切**：主 ISP 链路恢复后，EDGE-01 重新注入 OSPF 默认路由，核心重新优选 OSPF 默认路由。
- 出口路由器不向 ISP 通告内部网段；内部上网统一走出口 NAT。模拟 ISP 不运行 BGP。
- **eBGP 备选方案**：原设计考虑 AS 65000（出口）/65100（ISP-01）/65200（ISP-02）的 eBGP 方案；由于 PT 的限制未采用，保留为真实 IOS 环境的设计备选。
- **局限**：该方案依赖静态默认路由随接口失效而撤销；如果 ISP 上游故障而互联接口仍 up，本实验无法自动感知。这是 PT 环境下的取舍。
- 两个 ISP 是相互独立的模拟网络：故障前 `8.8.8.8` 可达、`9.9.9.9` 不可达；主 ISP 故障后预期 `9.9.9.9` 可达、`8.8.8.8` 不可达。

### 5.4 NAT / 服务发布

- NAT 在 R-EDGE-01/02 上执行；两台核心不做 NAT。
- 出口路由器：面向核心的 Gi0/0、Gi0/1 为 `ip nat inside`；面向 ISP 的 Gi0/2 为 `ip nat outside`。
- 地址转换范围：VLAN 10/20/30/40/50（用户、访客、服务器出站）；**不包括 VLAN 60（DMZ）和 VLAN 99（管理）**。
- 出站 PAT：`ip nat inside source list NAT-INSIDE interface Gi0/2 overload`（两台出口分别配置）。
- DMZ Web 发布：仅在 **R-EDGE-01** 上配置静态端口映射：

```text
ip nat inside source static tcp 10.10.60.10 80 203.0.113.1 80
```

  外部通过 `http://203.0.113.1` 访问 `SRV-WEB` 的 TCP 80。PT 不支持该静态 PAT 命令中的 `interface Gi0/2` 写法，因此显式写出 Gi0/2 的公网 IP `203.0.113.1`。R-EDGE-02 不做 DMZ 端口映射；因此该服务没有出口冗余，属于本阶段已知取舍。
- DMZ 服务器不做出站 NAT；DMZ 主动访问互联网不在本阶段验收范围。
- NAT 状态与主默认出口一致：DMZ 入向连接从 EDGE-01 进入，服务器回程默认经核心指向 EDGE-01，能够命中 EDGE-01 的 NAT 会话。

### 5.5 典型流量路径

| 场景 | 路径（正常状态） | 说明 |
|---|---|---|
| 研发 PC → 办公 PC | PC → SW-ACC-A1 → SW-CORE-01（HSRP Active / STP Root）→ 三层转发至 VLAN 20 → SW-ACC-B1 → PC | 两台 PC 的网关都由 CORE-01 承担 |
| 研发 PC → 互联网 | PC → SW-ACC-A1 → SW-CORE-01 → OSPF 默认路由（EDGE-01）→ NAT → R-ISP-01 → 8.8.8.8 | 备份路径为经 EDGE-02 的浮动静态默认路由（AD 120） |
| 访客 → 互联网 | Guest-PC1 → SW-ACC-A2 → SW-CORE-01（VLAN 40 入向 ACL）→ EDGE-01 NAT → ISP-01 | 访客到内网被 ACL 阻断 |
| 外部 → DMZ Web | EXT-PC → R-ISP-01 → EDGE-01 静态端口映射 → SW-CORE-01 → SW-DC-01 → SRV-WEB | 回程默认走 EDGE-01 |
| CORE-01 故障 | 接入交换机根端口与 HSRP 切换到 CORE-02；CORE-02 继续通过 OSPF 默认路由选 EDGE-01 | 业务恢复；详见 T4 |
| EDGE-01 / ISP-01 故障 | 核心默认路由切换到经 EDGE-02 的浮动静态路由；用户互联网流量走 EDGE-02 NAT | OSPF 默认路由撤销后浮动静态路由（AD 120）接管；DMZ Web 暂时不可用（仅 EDGE-01 发布） |

## 6. 安全设计

### 6.1 访问控制（ACL）

以下 ACL 在 **CORE-01 和 CORE-02 两台核心**上对称配置并应用到对应 SVI 的入方向：

```text
! GUEST-BLOCK：访客只能访问公网，不能访问任何私网/内网
deny ip 10.10.40.0 0.0.0.255 10.0.0.0 0.255.255.255
deny ip 10.10.40.0 0.0.0.255 172.16.0.0 0.15.255.255
deny ip 10.10.40.0 0.0.0.255 192.168.0.0 0.0.255.255
permit ip any any

! SALES-NO-SERVER：销售不能访问服务器区
deny ip 10.10.30.0 0.0.0.255 10.10.50.0 0.0.0.255
permit ip any any

! DMZ-NO-INTERNAL：DMZ 不能主动访问内网
deny ip 10.10.60.0 0.0.0.255 10.0.0.0 0.255.255.255
deny ip 10.10.60.0 0.0.0.255 172.16.0.0 0.15.255.255
deny ip 10.10.60.0 0.0.0.255 192.168.0.0 0.0.255.255
permit ip any any
```

| ACL | 应用位置 | 方向 | 作用 |
|---|---|---|---|
| GUEST-BLOCK | CORE-01/02 `interface Vlan40` | in | 访客隔离 |
| SALES-NO-SERVER | CORE-01/02 `interface Vlan30` | in | 销售→服务器区阻断 |
| DMZ-NO-INTERNAL | CORE-01/02 `interface Vlan60` | in | DMZ→内网阻断 |
| MGMT-ONLY（标准 ACL 90） | 所有企业设备 `line vty` | 入向 | 仅 MGMT-PC 可登录 |

管理面访问控制（在所有核心、接入、出口设备上）：

```text
access-list 90 permit host 10.10.99.10
access-list 90 deny any
line vty 0 4
 access-class 90 in
 transport input ssh
```

> 说明：VTY ACL 的 permit 只精确允许管理终端 `10.10.99.10`；新增管理员时需要更新 ACL。非管理网段可以 ping 部分管理地址（取决于路由），但无法建立 SSH/Telnet 会话。公网入向未配置额外 ACL；本阶段只暴露 EDGE-01 的 TCP 80 静态映射，状态化防火墙属于后续阶段。

> Packet Tracer 限制：在 VLAN SVI 上应用 `ip access-group ... in` 后，`show running-config` 与 `show ip interface` 可能不显示绑定；用实际业务流量（如销售 PC 访问服务器区超时）判断。保存并重新打开 `.pkt` 后如发现隔离失效，需要在 CORE-01/02 重新输入三条绑定命令（ACL 定义无需重建），见附录 A.2。

### 6.2 设备与端口加固

| 措施 | 范围 | 说明 |
|---|---|---|
| 统一 hostname、enable secret、console/vty 口令、Banner | 所有企业设备 | 使用实验专用口令，不提交真实密钥 |
| SSH v2 + `transport input ssh` | 核心、接入、出口 | 需要 hostname/domain-name 与 RSA key；若 PT 不支持则退化为受 VTY ACL 限制的 Telnet 并记录 |
| 管理 VLAN 99 独立 | 全部交换机 | 管理地址静态；接入交换机网关 `10.10.99.1` |
| VTP transparent + 显式 Trunk | 所有交换机 | Trunk 明配 `encapsulation dot1q`、`mode trunk`、允许 VLAN 列表、`nonegotiate` |
| 未使用端口 shutdown | 所有交换机 | 防止误接与未授权接入 |
| port-security | 所有接入口 | `maximum 1`、`sticky`、`violation restrict` |
| PortFast + BPDU guard | 所有终端/服务器接入口 | 防止主机端口参与 STP；违规端口可定位 |
| 禁用 Telnet / 仅管理网段可登录 | 所有企业设备 | `line vty` + ACL 90 |
| 无明文口令 | 所有企业设备 | 使用 enable secret、username secret；可配合 `service password-encryption` |

### 6.3 权限矩阵

| 源 ↓ / 目的 → | 研发/办公 | 销售 | 访客 | 服务器 | DMZ | 管理 VLAN 99 | 互联网 |
|---|---|---|---|---|---|---|---|
| 研发/办公 | 允许 | 允许 | 允许 | 允许 | 允许 | 仅路由可达，VTY 登录拒绝 | 允许（NAT） |
| 销售 | 允许 | 允许 | 允许 | **拒绝** | 允许 | VTY 登录拒绝 | 允许（NAT） |
| 访客 | **拒绝** | **拒绝** | 同网段二层 | **拒绝** | **拒绝** | **拒绝** | 允许（NAT） |
| DMZ | **拒绝** | **拒绝** | **拒绝** | **拒绝** | 同网段二层 | **拒绝** | 不在验收范围 |
| 外部 | 拒绝（无 NAT/无路由） | 拒绝 | 拒绝 | 拒绝 | 仅 TCP 80 → SRV-WEB | 拒绝 | — |
| MGMT-PC | 允许（管理） | 允许（管理） | 允许 | 允许 | 允许 | 允许（SSH） | 不要求 |

## 7. 测试计划

**测量方法**：PC 上持续 ping（若 PT 不支持 `-t`，则反复执行 ping 并计时）；记录最后一次成功、第一次恢复成功、丢包数量。命令输出与截图保存到 `tests/`。

**模拟互联网端点**：`8.8.8.8`（R-ISP-01）、`9.9.9.9`（R-ISP-02）。两个 ISP 相互独立，故障前 9.9.9.9 不通、故障后 8.8.8.8 不通是预期现象。

| 编号 | 测试项 | 步骤 | 期望结果 | 证据 |
|---|---|---|---|---|
| T0 | 基线状态 | 核心/出口执行 `show ip ospf neighbor`、`show ip route 0.0.0.0`、`show standby brief`；核心执行 `show spanning-tree vlan 10`；出口执行 `show ip route 0.0.0.0`；PC 执行 `ipconfig` | OSPF 邻居 FULL；核心默认路由经 OSPF 指向 EDGE-01；两台出口各有静态默认路由；核心 HSRP 状态和根桥符合设计 | 命令输出截图 |
| T1 | DHCP 与基础连通 | R&D-PC1 `ipconfig`；ping R&D-PC2、Office-PC1、SRV-FILE；在 SRV-SVC 查看 DHCP 地址池绑定 | 获取 10.10.10.x、网关 .1、DNS 10.10.50.10；ping 通；服务器有绑定记录 | T1 记录 |
| T2 | 访问控制策略 | Sales-PC1 ping SRV-FILE 和 8.8.8.8；Guest-PC1 ping R&D/Office/服务器/DMZ/管理地址和 8.8.8.8 | 销售→服务器超时、销售→8.8.8.8 通；访客→任何内网地址超时、访客→8.8.8.8 通 | T2 记录 |
| T3 | DMZ 隔离与 Web 发布 | SRV-WEB 上 ping SRV-FILE；EXT-PC 浏览器访问 `http://203.0.113.1` | DMZ→内网超时；外部浏览器能打开 Web 默认页 | T3 记录 |
| T4 | 主核心故障 | R&D-PC1 持续 ping SRV-FILE；在 CORE-01 对 Fa0/1–Fa0/7 执行 shutdown（模拟核心隔离）；观察恢复；恢复接口 | 业务短暂中断后恢复；CORE-02 成为 HSRP Active；接入交换机根端口转向 CORE-02；恢复后 CORE-01 通过 preempt 回落 | T4 记录，含丢包数与恢复时间 |
| T5 | 主 ISP 故障 | 故障前 ping 8.8.8.8、9.9.9.9；在 EDGE-01 shutdown Gi0/2；再 ping 8.8.8.8、9.9.9.9；核心执行 `show ip route 0.0.0.0`；恢复接口 | 故障前 8.8.8.8 通、9.9.9.9 不通；故障后 8.8.8.8 不通、9.9.9.9 通；核心默认路由切换至经 EDGE-02 的浮动静态默认路由（AD 120） | T5 记录，含恢复时间与路由表 |
| T6 | 接入单上联故障 | R&D-PC1 持续 ping SRV-FILE；在 SW-ACC-A1 shutdown Gi0/1（到 CORE-01 的上联）；观察恢复；恢复接口 | 业务恢复；SW-ACC-A1 根端口切换到 Gi0/2；HSRP/STP 状态与恢复后的路径一致 | T6 记录，含恢复时间与 STP 输出 |
| T7 | 管理面隔离 | 从 R&D-PC1 尝试 SSH 到 SW-ACC-A1/A2 等设备；从 MGMT-PC SSH 到 SW-ACC-A1、SW-CORE-01、R-EDGE-01 | 非管理源全部失败；MGMT-PC 全部成功；仅允许 SSH（Telnet 关闭） | T7 记录 |
| T8 | 端口安全 | 将 R&D-PC1 从 SW-ACC-A1 Fa0/1 拔下，换接 R&D-PC2；在交换机 `show port-security interface Fa0/1` | 端口安全违规计数增加；非授权终端无法通信（restrict）；恢复原接线 | T8 记录 |

**证据采集命令清单**

- PC：`ipconfig`、`ping`、`tracert`
- 核心：`show standby brief`、`show ip route`、`show ip route 0.0.0.0`、`show ip ospf neighbor`、`show spanning-tree vlan 10`、`show interfaces trunk`、`show running-config | include ip route`
- 出口：`show ip route 0.0.0.0`、`show ip nat translations`、`show ip route`、`show running-config | include ip nat`
- 接入：`show vlan brief`、`show interfaces trunk`、`show port-security interface Fa0/1`、`show spanning-tree vlan 10`

## 8. 验收指标

| 指标 | 目标值 | 测量方法 | 实测 |
|---|---|---|---|
| 设备与拓扑 | 8 台网络设备（不含 ISP）；双核心、双出口、4 台接入均双上联 | 设备清点、拓扑核对 | 符合：21 台设备、26 条链路 |
| 地址与 DHCP | 4 个 DHCP 客户端（研发/办公/销售/访客）100% 获取正确地址、网关 | T1 | 通过：R&D-PC1 .10.101、Office-PC1 .20.100、Sales-PC1 .30.100、Guest-PC1 .40.100，网关均为 `.1` |
| 基础连通 | 测试 PC 到同网段、跨 VLAN、服务器均成功 | T1 | 通过（操作者确认） |
| 隔离策略 | 访客/销售/DMZ 的违规访问成功数为 0；允许的互联网访问成功 | T2、T3 | 通过（操作者确认）；DMZ Web 外部访问成功 |
| 核心故障恢复 | 业务恢复时间 ≤ 30 s；HSRP Active 切至 CORE-02；STP 根桥切至 CORE-02 | T4 | 功能通过；**未精确计时/丢包** |
| 主 ISP 故障恢复 | 备 ISP 可用，业务恢复时间 ≤ 30 s；核心默认路由切至 EDGE-02 | T5 | 通过（补齐 EDGE-02 NAT 后）；**未精确计时** |
| 接入单上联故障恢复 | 业务恢复时间 ≤ 10 s；STP 备用链路提升 | T6 | 功能通过；**未精确计时** |
| 管理面 | 仅 MGMT-PC 可 SSH；非管理源成功数为 0 | T7 | 通过（操作者确认） |
| 端口安全 | 违规接入可被检测并阻断 | T8 | 通过（操作者确认） |
| 路由协议状态 | OSPF 邻居 FULL；核心默认路由指向 EDGE-01，主 ISP 故障后可经 EDGE-02 备份路径出网 | T0、T5 | 通过：核心各 3 个 FULL、出口各 2 个 FULL；默认路由符合设计 |
| 配置基线 | 8 台网络设备命名、口令、Banner、SSH、VTY ACL、未用端口 shutdown 全部完成 | 配置核查 | 已核对（操作者确认） |

> 2026-12-24 功能验收结果已回填。受 PT 的 PC 不支持持续 ping 限制，T4–T6 仅做手动前后 ping 验证，恢复时间/丢包数未精确计量，不能视为时间指标已达标。完整记录和证据见 [验收测试记录](../tests/test-record.md) 与 [验收报告](../ACCEPTANCE-REPORT.md)。

## 9. 设计决策与取舍

| 决策 | 选择 | 备选 | 理由 / 代价 |
|---|---|---|---|
| 网关冗余协议 | HSRP | VRRP | Cisco 环境及 PT 支持成熟；缺点是厂商私有 |
| STP 根桥与 HSRP Active | 全部放在 CORE-01 | 每 VLAN 分布在两台核心 | 路径确定、避免非对称；代价是 CORE-01 承担全部转发，资源不均衡 |
| 接入冗余方式 | 双上联 + STP | EtherChannel / 三层接入 | 简单、CCNA 覆盖；STP 会阻塞一条上联，带宽不能叠加 |
| 出口与核心连接 | 每台出口同时连两台核心 | 每台出口只连一台核心 | 避免核心单点导致出口不可达；代价是 4 条 OSPF 互联、配置更复杂 |
| 出口主备协议 | EDGE-01 静态默认 + OSPF 默认注入（主）；核心经 EDGE-02 的浮动静态默认路由（AD 120，备） | eBGP 接收默认路由 | PT 不支持 eBGP `default-originate` 与 OSPF `metric` 参数；静态默认 + 浮动静态备份可在 PT 中验证主备切换，eBGP 方案保留为真实 IOS 备选 |
| NAT 位置 | 出口路由器 | 核心交换机 | 每 ISP 独立 NAT，核心保持纯路由；DMZ 发布和回程与主出口绑定 |
| DHCP 架构 | 服务器区单台 DHCP + 双核心 relay | 核心直接做 DHCP / 双服务器 | 集中管理、符合需求；单服务器是单点，双核心 relay 可能在切换时出现重复请求 |
| 服务器与 DMZ 接入 | 共用 SW-DC-01，VLAN 50/60 隔离 | 独立 DMZ 交换机 | 节约设备数量；SW-DC-01 是服务器/DMZ 的单点 |
| 管理方式 | VLAN 99 + VTY ACL 仅允许 10.10.99.10；路由器用 Loopback0 管理 | 全管理网段可登录 | 最小权限；新增管理员需更新 ACL |
| 管理 VLAN 的已知限制 | VLAN 99 横跨全部接入交换机 | 独立 OOB 管理网络 | 单台接入交换机只断一条上联时，管理 SVI 的 HSRP 状态与 STP 路径可能不一致，管理流量可能短暂不可达；业务 VLAN 不受影响；后续用 OOB 或路由化管理解决 |
| 互联网模拟 | 两个独立 ISP + 两个 Loopback 端点 + 一台 EXT-PC | 单一 ISP / 云设备 | 可验证主备切换与外部 Web，但两个模拟 ISP 之间不互通，验收解释成本较高 |
| 安全实现 | 核心 ACL + 出口 NAT/静态端口映射 | 独立防火墙 / ASA | PT 不提供完整状态化防火墙；ACL 能覆盖本阶段访问控制需求 |
| 报文转发控制 | 两个核心对称配置 HSRP 与 ACL | 只在主核心配置 | 故障切换后策略不丢失；配置工作量翻倍 |

---

## 附录 A：实施顺序与易错点

### A.1 建议配置顺序

1. **基础二层**：设置 hostname、口令、VTP transparent；创建 VLAN；配置 Trunk（核心侧先 `switchport trunk encapsulation dot1q`）；接入端口划分 VLAN；未用端口 shutdown。
2. **STP 与接口安全**：全局 `rapid-pvst`；CORE-01 root primary、CORE-02 root secondary；接入口 PortFast + BPDU guard + port-security。
3. **核心三层与网关**：核心开启 `ip routing`；路由口 `no switchport`；创建 SVI；配置 HSRP（VIP .1、优先级、preempt）；接入交换机配置管理 SVI 与默认网关 `.1`。
4. **OSPF**：核心与出口配置 OSPF Area 0、router-id；核心 SVI `passive-interface`；互联口 `point-to-point`；确认邻居 FULL。
5. **出口路由**：配置接口地址；两台出口各配置指向 ISP 的静态默认路由；在 EDGE-01 配置 `default-information originate`（不带 metric）；在 CORE-01/02 配置指向 EDGE-02 的浮动静态默认路由，AD 120；确认主/备默认路由符合预期。
6. **NAT 与 DMZ 发布**：配置 inside/outside、NAT ACL（10/20/30/40/50）、overload；在 EDGE-01 配置 TCP 80 静态端口映射（PT 使用显式公网 IP 语法：`ip nat inside source static tcp 10.10.60.10 80 203.0.113.1 80`）。
7. **DHCP**：SRV-SVC 配静态地址与地址池；核心 SVI 配 `ip helper-address 10.10.50.10`；PC 验证获取地址。
8. **安全与管理面**：核心 SVI 应用 ACL；所有设备配置 SSH、VTY ACL 90、Banner；核对未用端口和 port-security。
9. **基线检查与测试**：先采集 T0 状态，再按 T1–T8 执行；每次改动后 `write`/保存 `.pkt`。

### A.2 易错点清单

- 核心忘记 `ip routing` → VLAN 之间不通。
- 3560 Trunk 端口未先 `switchport trunk encapsulation dot1q`；或核心侧/接入侧允许 VLAN 列表不一致。
- 路由口忘记 `no switchport`，导致接口仍处于二层模式。
- STP 根桥与 HSRP Active 不一致 → 需要排查非对称路径或丢包。
- OSPF 没有在用户 SVI 上配置 passive-interface，导致用户网段收到 Hello；或者把不应参与 OSPF 的接口宣告进去。
- 出口没有默认路由却配置了 `default-information originate` → OSPF 不注入默认路由；先确认 `show ip route 0.0.0.0`。
- 把 NAT 的 inside/outside 配反，或在 NAT ACL 中误包含 VLAN 60/99。
- DMZ 静态端口映射只应出现在 EDGE-01 的 Gi0/2。
- VTY 忘记 `transport input ssh` 或 ACL 90，导致测试和管理不一致；生成 RSA key 前需先设置 hostname 和 `ip domain-name`。
- DHCP 服务器网关写成了服务器物理地址而非 HSRP VIP `.1`。
- 测试 T5 时误以为 8.8.8.8 仍应可达：两个模拟 ISP 相互独立，主 ISP 断后应改为验证 9.9.9.9。
- 测试 T4 时在 CORE-01 上只关闭部分接口，无法模拟完整核心故障；建议关闭 Fa0/1–Fa0/7 并记录恢复过程。
- 修改接入口的 port-security 粘滞 MAC 后换设备，需要清理粘滞/重新学习，否则会被 restriction 阻断。
- PT 不支持 `neighbor ... default-originate` 和 `default-information originate metric`，不要按旧版 eBGP/20 metric 方案输入；按 §5.3 的静态默认 + 浮动静态方案。
- PT 不支持 `ip nat inside source static ... interface Gi0/2 80`；使用显式公网 IP `203.0.113.1`。
- PT 在 VLAN SVI 上的 ACL 绑定可能不显示且重载后失效：以实际流量判断；保存重开后必要时在两台核心重新执行 `ip access-group ... in`。
- 测试 ACL 前先确认 CORE-01 和 CORE-02 都已绑定三条 ACL；HSRP 切到 CORE-02 后也需要相同策略。
