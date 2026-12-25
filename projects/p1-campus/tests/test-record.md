# P1 企业园区网 · 验收测试记录

> 测试日期：2026-12-24（截图证据补充：2026-12-25）
>
> 对应配置：[p1-campus.pkt](../p1-campus.pkt)（提交 `0ec76f4`）
>
> 测试环境：Cisco Packet Tracer（Windows）

## 测试方法说明

- 按设计文档 §7 执行 T0–T8。
- T0、T1、T2、T3、T4、T5、T6（部分）、T7 与 T8 的关键结果保留了终端截图，见 [evidence](evidence/)。
- Packet Tracer 的 PC 不支持稳定可用的持续 ping；T4–T6 采用手动前后 ping 观察中断与恢复，未记录精确的恢复秒数和丢包数。因此本记录只给出功能结论，不把时间指标写成“已测量达标”。
- T4 的恢复后回切、T6 的部分状态仍由操作者现场确认；没有逐项保留原始截图的项目已在表中注明。这里只记录实际看到或由操作者确认的结论，没有补造输出。

## 结果汇总

| 编号 | 项目 | 结果 | 实测摘要 |
|---|---|---|---|
| T0 | 基线状态 | 通过 | CORE-01/02 各有 3 个 OSPF 邻居 FULL，EDGE-01/02 各有 2 个 FULL；核心默认路由经 OSPF 指向 EDGE-01；出口静态默认正确；CORE-01 为 7 组 HSRP Active；CORE-01 为 VLAN 10/99 的 STP 根桥 |
| T1 | DHCP 与基础连通 | 通过 | 四类用户 PC 均获得正确网段地址；R&D-PC1 ping R&D-PC2 `10.10.10.100` 4/4 成功；ping Office-PC1 `10.10.20.100` 和 SRV-FILE `10.10.50.20` 时首包 1 次超时、后 3 个回复成功（跨网段首次 ARP/转发延迟），随后重测可达（[截图 1](evidence/t1-rd-pc1-pings-1.png)、[截图 2](evidence/t1-rd-pc1-pings-2.png)） |
| T2 | 访问控制策略 | 通过 | Sales-PC1→SRV-FILE：100% 丢失，来自 `10.10.30.2` 的 `Destination host unreachable`；Sales-PC1→8.8.8.8：4/4 成功（[截图](evidence/t2-sales-pc1-acl-internet.png)）。Guest-PC1→R&D/Office/服务区/DMZ/管理地址共 5 个目标均 100% 丢失，来自 `10.10.40.2` 的 `Destination host unreachable`（[截图 1](evidence/t2-guest-pc1-internal-blocked-1.png)、[截图 2](evidence/t2-guest-pc1-internal-blocked-2.png)）；Guest-PC1→8.8.8.8：3/4 成功，1 个包超时（[续图](evidence/t2-guest-pc1-internal-blocked-2.png)） |
| T3 | DMZ 隔离与 Web 发布 | 通过 | EXT-PC 浏览器打开 `http://203.0.113.1` 显示 Cisco Packet Tracer 默认页（[截图](evidence/t3-ext-pc-web.png)）；EDGE-01 上存在 `tcp 203.0.113.1:80 → 10.10.60.10:80` 的静态转换；SRV-WEB ping 10.10.50.20：100% 丢失，来自 `10.10.60.2` 的 `Destination host unreachable`（[截图](evidence/t3-srvweb-internal-blocked.png)） |
| T4 | 主核心故障 | 功能通过 | CORE-01 隔离后，CORE-02 的 `show standby brief` 显示 7 个 HSRP 组均为 Active，`show spanning-tree vlan 10` 显示 `This bridge is the root`（[HSRP 截图](evidence/t4-core02-hsrp-active.png)、[STP 截图](evidence/t4-core02-stp-root.png)）；R&D-PC1 到 SRV-FILE 的中断后恢复并可见 ping 恢复输出（[截图](evidence/rd-pc1-recovery-ping-1.png)）；恢复接口后回切由操作者确认。未精确计时 |
| T5 | 主 ISP 故障 | 通过（修复后） | 故障期间 CORE-01/02 默认路由变为经 EDGE-02 的静态路由（AD 120）；补上 EDGE-02 的 NAT 后 `9.9.9.9` 可达；恢复后回到主路径。未精确计时 |
| T6 | 接入单上联故障 | 通过 | SW-ACC-A1 的 Gi0/1 shutdown → no shutdown 命令与链路状态日志见 [截图](evidence/t6-a1-uplink-shutdown-restore.png)；R&D-PC1 到 SRV-FILE 的恢复 ping 见 [截图](evidence/rd-pc1-recovery-ping-2.png)；业务恢复与回切由操作者确认。未附故障期间 `show spanning-tree vlan 10` 截图，未精确计时 |
| T7 | 管理面隔离 | 通过 | MGMT-PC SSH 到 SW-ACC-A1、SW-CORE-01、R-EDGE-01 成功（[截图](evidence/t7-mgmt-pc-ssh-success.png)；A1 登录前两次密码输入错误、第三次成功）；R&D-PC1 的 SSH 尝试全部失败（A1 被 foreign host 关闭连接，CORE-01/EDGE-01 被拒绝，[截图](evidence/t7-rd-pc1-ssh-denied.png)）；8 台企业设备的 VTY 配置为 `transport input ssh`、ACL 90 限制管理源（操作者确认） |
| T8 | 端口安全 | 通过 | 将 R&D-PC2 换接到 SW-ACC-A1 Fa0/1 后无法通信；SW-ACC-A1 上 `Port Status: Secure-up`、`Violation Mode: Restrict`、`Security Violation Count` 从 2 增至 4，并出现 `PSECURE_VIOLATION` 日志；恢复原始接线后 R&D-PC1 通信恢复（操作者确认；[截图](evidence/t8-port-security-violations.png)） |

## T0 实测数据

### OSPF 与默认路由

- CORE-01：邻居 `10.10.99.3`（Fa0/1）、`10.10.99.21`（Fa0/2）、`10.10.99.22`（Fa0/3），均 FULL；`0.0.0.0/0` 为 OSPF E2，下一跳 `10.0.0.6`。
- CORE-02：邻居 `10.10.99.21`（Fa0/2）、`10.10.99.2`（Fa0/1）、`10.10.99.22`（Fa0/3），均 FULL；`0.0.0.0/0` 为 OSPF E2，下一跳 `10.0.0.10`。
- EDGE-01：静态默认路由下一跳 `203.0.113.2`。
- EDGE-02：静态默认路由下一跳 `198.51.100.2`。
- [CORE-01 OSPF 与默认路由](evidence/t0-core01-ospf-default-hsrp.png)
- [CORE-02 OSPF 与默认路由](evidence/t0-core02-ospf-default-hsrp.png)
- [EDGE-01 默认路由](evidence/t0-edge01-default.png)
- [EDGE-02 默认路由](evidence/t0-edge02-default.png)

### HSRP 与 STP

- HSRP 修复前发现 CORE-01 的 V199 优先级为 100、处于 Standby，CORE-02 为 Active；与设计“CORE-01 全部 7 组 Active”不一致。[修复前 CORE-01](evidence/t0-before-fix-core01-hsrp-v199.png)、[修复前 CORE-02](evidence/t0-before-fix-core02-hsrp-v199.png)
- 在 CORE-01 的 Vlan99 补 `standby 99 priority 110` 后，CORE-01 的 7 个 HSRP 组均为 Active，CORE-02 的对应组为 Standby（操作者确认；V199 修复后的 Standby 状态见 CORE-02 STP 截图顶部）。
- STP（Rapid-PVST）：
  - CORE-01 的 VLAN 10：Root ID `24586 / 0090.0C04.46EB`，`This bridge is the root`；VLAN 99：Root ID `24675 / 0090.0C04.46EB`，同样为根桥。
  - CORE-02 的 VLAN 10：Root ID `24586 / 0090.0C04.46EB`，到根桥开销 38，根端口 `Fa0/4`；VLAN 99：Root ID `24675 / 0090.0C04.46EB`，开销 38，根端口 `Fa0/7`。CORE-02 不是根桥。
  - [CORE-01 VLAN 10 STP](evidence/t0-stp-core01-vlan10.png)
  - [CORE-01 VLAN 99 STP](evidence/t0-stp-core01-vlan99.png)
  - [CORE-02 VLAN 10 / VLAN 99 STP](evidence/t0-stp-core02-vlan10-vlan99.png)

### DHCP 地址

| 测试 PC | 获取地址 | 掩码 | 网关 | 备注 |
|---|---|---|---|---|
| R&D-PC1 | 10.10.10.101 | /24 | 10.10.10.1 | DNS 10.10.50.10；[截图](evidence/t0-rd-pc1-dhcp.png) |
| Office-PC1 | 10.10.20.100 | /24 | 10.10.20.1 | [截图](evidence/t0-office-pc1-dhcp.png) |
| Sales-PC1 | 10.10.30.100 | /24 | 10.10.30.1 | [截图](evidence/t0-sales-pc1-dhcp.png) |
| Guest-PC1 | 10.10.40.100 | /24 | 10.10.40.1 | [截图](evidence/t0-guest-pc1-dhcp.png) |

## T3 / T5 关键补充

- T3 静态端口映射：EDGE-01 上 `show ip nat translations` 看到 TCP `203.0.113.1:80` 对应 `10.10.60.10:80`；[截图](evidence/t3-edge01-static-port-mapping.png)。EXT-PC 浏览器打开 `http://203.0.113.1`，显示 Cisco Packet Tracer 默认页；[浏览器截图](evidence/t3-ext-pc-web.png)。
- T5 故障中核心默认路由：
  - CORE-01：`0.0.0.0/0` 为 static，AD 120，下一跳 `10.0.0.14`；[截图](evidence/t5-core01-floating-static.png)
  - CORE-02：`0.0.0.0/0` 为 static，AD 120，下一跳 `10.0.0.18`；[截图](evidence/t5-core02-floating-static.png)
- 首次 T5 重测时发现 EDGE-02 没有 NAT，导致核心切到 EDGE-02 后 `9.9.9.9` 不通。在 EDGE-02 补齐 `NAT-INSIDE`、inside/outside 与 `overload` 后，故障状态下 `9.9.9.9` 可达，恢复主链路后回到主路径（操作者确认）。
- T4/T6 的手动恢复 ping 截图均来自 R&D-PC1 → 10.10.50.20，显示恢复后开始收到 Reply；没有精确记录故障起止秒数。

## 测试中发现并修复的问题

| 问题 | 定位 | 处理 |
|---|---|---|
| EDGE-02 与 ISP-02 直连异常 | M03-2 直连检查 | 已恢复，后续 OSPF 邻居 FULL |
| 接入端口全部还在 VLAN 1 | SW-DC-01 等 `show vlan brief` | 为 A1/A2/B1/DC-01 补齐 access VLAN、PortFast、BPDU guard、port-security；未用端口 shutdown |
| DHCP 获取到 APIPA | 接入端口不在 VLAN；服务器端口也在 VLAN 1 | 修复端口 VLAN 后，`ipconfig /renew` 取得地址 |
| CORE-01 的 VLAN 99 HSRP 为 Standby | T0 的 `show standby brief` | CORE-01 的 Vlan99 设置 `standby 99 priority 110`，恢复为 Active |
| eBGP default-originate、OSPF metric 参数在 PT 中无效 | 配置阶段命令报错 | 改用静态默认 + OSPF 默认注入（仅 EDGE-01）+ 核心浮动静态备份 |
| PT 不支持 `show running-config interface Vlan30`、`show spanning-tree root`、静态 PAT 的 `interface` 关键字 | 验证命令/配置命令返回 Invalid input | 改用 `show ip interface`、`show spanning-tree vlan 10`、显式公网 IP 的静态 PAT |
| VLAN SVI 上的 ACL 不出现在 `show running-config` / `show ip interface` | PT 已知显示/持久化限制 | 用实际业务流量判断；重开 `.pkt` 后如隔离失效，重新在两台核心执行三条 `ip access-group ... in` |
| T5 故障时 `9.9.9.9` 不通 | 核心已切到 EDGE-02，但 EDGE-02 未配置 NAT | 在 EDGE-02 补齐 NAT 后 T5 通过 |

## 尚未留档 / 后续补强

- T4–T6 未记录精确恢复秒数、丢包数；验收结论仅到功能通过。若需要时间数据，应在后续测试中用秒表手动计时并记录。
- T6 的故障期间 SW-ACC-A1 `show spanning-tree vlan 10` 截图、T5 修复后的 `9.9.9.9` 成功 ping 截图尚未补；T4 的回切状态由操作者确认。
- 各设备 `show running-config` 文本导出仍待补充到 `configs/`。
