# P1 企业园区网 · 验收报告

> 日期：2026-12-24（证据补充 2026-12-25） ｜ 对应配置：[p1-campus.pkt](p1-campus.pkt)（提交 `0ec76f4`）
>
> 相关文档：[详细设计](design/design.md) ｜ [验收测试记录](tests/test-record.md) ｜ [测试证据](tests/evidence/)

## 1. 验收结论

本项目的 **T0–T8 功能验收项经手动测试通过**。验收覆盖：基础路由与网关冗余、DHCP、访问控制、DMZ Web 发布、主核心故障、主 ISP 故障、接入单上联故障、管理面隔离和端口安全。

受 Packet Tracer 的 PC 不支持持续 ping 限制，T4–T6 的故障恢复时间与丢包数**没有精确计量**；本报告只声明功能恢复，不声明这些时间指标已达到设计目标值。

## 2. 实现摘要

| 项目 | 实现 |
|---|---|
| 网络规模 | 8 台企业网络设备（2 核心 + 4 接入 + 2 出口）+ 2 台模拟 ISP + 11 台终端/服务器；26 条链路 |
| 二层 | 7 个 VLAN；Rapid-PVST；CORE-01 主根、CORE-02 备根；核心与接入双上联 Trunk |
| 网关冗余 | HSRP：VLAN 10/20/30/40/50/60/99，VIP `.1`；CORE-01 优先级 110（Active），CORE-02 优先级 100（Standby），均 preempt |
| 路由 | OSPF Area 0；核心用户侧 SVI 为 passive；互联口为 point-to-point |
| 双 ISP 主备 | EDGE-01/02 各配置指向 ISP 的静态默认路由；EDGE-01 以 `default-information originate` 向 OSPF 注入默认路由；CORE-01/02 配置经 EDGE-02 的浮动静态默认路由（AD 120）作为备份 |
| NAT / 发布 | 两台出口执行 NAT/PAT（VLAN 10/20/30/40/50）；EDGE-01 静态端口映射 `203.0.113.1:80 → 10.10.60.10:80` |
| DHCP | SRV-SVC 建 RND/OFFICE/SALES/GUEST 四个池（起始 `.100`）；核心 SVI 配 helper；管理 PC、服务器使用静态地址 |
| 安全 | 核心 ACL：GUEST-BLOCK、SALES-NO-SERVER、DMZ-NO-INTERNAL；所有企业设备 SSH + VTY ACL 90（仅 10.10.99.10）；接入口 PortFast、BPDU guard、port-security；未用端口 shutdown |

### 与最初设计基线的差异

PT 不支持 eBGP 的 `neighbor ... default-originate`，也不支持 OSPF `default-information originate metric` 参数。因此没有在 PT 中配置 eBGP，改用“出口静态默认 + OSPF 默认注入（主）+ 核心浮动静态默认路由（AD 120，备）”。eBGP 方案保留在设计中作为真实 IOS 环境的备选。该差异和 PT 相关限制已写入 [设计文档 §5.3 与 §9](design/design.md)。

## 3. 测试结果

| 编号 | 测试项 | 结果 | 关键证据 / 说明 |
|---|---|---|---|
| T0 | 基线状态 | 通过 | 核心各 3 个 OSPF FULL、出口各 2 个 FULL；核心默认路由经 OSPF 指向 EDGE-01；出口静态默认正确；STP 根桥为 CORE-01；见 [T0 数据](tests/test-record.md#t0-实测数据) |
| T1 | DHCP 与基础连通 | 通过 | R&D-PC1 `10.10.10.101`、Office-PC1 `.20.100`、Sales-PC1 `.30.100`、Guest-PC1 `.40.100`；R&D-PC1 到 R&D-PC2 `10.10.10.100` 的 ping 4/4 成功；到 Office-PC1 `10.10.20.100` 和 SRV-FILE `10.10.50.20` 的首次跨网段 ping 首包超时、后 3 个回复成功，重测可达（[T1 截图](tests/evidence/t1-rd-pc1-pings-1.png)、[续图](tests/evidence/t1-rd-pc1-pings-2.png)） |
| T2 | 访问控制策略 | 通过 | Sales-PC1→SRV-FILE：100% 丢失，来自 `10.10.30.2` 的 Destination host unreachable；Sales-PC1→8.8.8.8：4/4 成功（[Sales 截图](tests/evidence/t2-sales-pc1-acl-internet.png)）；Guest-PC1→5 个内网目标全部被拒，→8.8.8.8 3/4 成功（[截图 1](tests/evidence/t2-guest-pc1-internal-blocked-1.png)、[截图 2](tests/evidence/t2-guest-pc1-internal-blocked-2.png)） |
| T3 | DMZ 隔离与 Web 发布 | 通过 | EXT-PC 浏览器打开 `http://203.0.113.1` 显示 Cisco Packet Tracer 页面（[截图](tests/evidence/t3-ext-pc-web.png)）；EDGE-01 的静态 NAT 条目已截图；SRV-WEB ping 10.10.50.20 被拒绝，100% 丢失（[截图](tests/evidence/t3-srvweb-internal-blocked.png)） |
| T4 | 主核心故障 | 功能通过 | CORE-01 隔离后，CORE-02 的 7 组 HSRP 均为 Active（[截图](tests/evidence/t4-core02-hsrp-active.png)），并成为 VLAN 10 的 STP 根桥（[截图](tests/evidence/t4-core02-stp-root.png)）；R&D-PC1 到 SRV-FILE 的恢复 ping 见 [截图](tests/evidence/rd-pc1-recovery-ping-1.png)；恢复接口后回切由操作者确认。未精确计时 |
| T5 | 主 ISP 故障 | 通过（修复后） | 关 EDGE-01 Gi0/2 后，CORE-01/02 默认路由变为经 EDGE-02 的静态路由（AD 120）；补齐 EDGE-02 的 NAT 后 `9.9.9.9` 可达，恢复后回到主路径 |
| T6 | 接入单上联故障 | 通过 | SW-ACC-A1 Gi0/1 的 shutdown → no shutdown 日志见 [截图](tests/evidence/t6-a1-uplink-shutdown-restore.png)；R&D-PC1 到 SRV-FILE 的恢复 ping 见 [截图](tests/evidence/rd-pc1-recovery-ping-2.png)；业务恢复与回切由操作者确认；未附故障期间 A1 的 STP 截图 |
| T7 | 管理面隔离 | 通过 | MGMT-PC SSH 到 A1/CORE-01/EDGE-01 成功（[截图](tests/evidence/t7-mgmt-pc-ssh-success.png)；A1 前两次密码输入错误后成功）；R&D-PC1 的 SSH 全部被拒（[截图](tests/evidence/t7-rd-pc1-ssh-denied.png)）；8 台企业设备的 VTY 配置已核对（操作者确认） |
| T8 | 端口安全 | 通过 | 将 R&D-PC2 换接到 SW-ACC-A1 Fa0/1 后无法通信；`Security Violation Count` 从 2 增至 4，日志显示 `PSECURE_VIOLATION`（[截图](tests/evidence/t8-port-security-violations.png)）；恢复接线后 R&D-PC1 恢复正常（操作者确认） |

![核对 T0：核心的 OSPF 邻居与默认路由](tests/evidence/t0-core01-ospf-default-hsrp.png)

![T3：EDGE-01 的 DMZ Web 静态端口映射](tests/evidence/t3-edge01-static-port-mapping.png)

![T3：EXT-PC 通过 EDGE-01 静态端口映射打开 SRV-WEB 页面](tests/evidence/t3-ext-pc-web.png)

![T8：R&D-PC2 换接到 Fa0/1 后端口安全的违规计数增加](tests/evidence/t8-port-security-violations.png)

更详细的命令摘要、逐项证据和遗留缺口见 [验收测试记录](tests/test-record.md)。

## 4. 测试中发现并修复的问题

1. **接入端口未划入 VLAN**：接入交换机最初只有 VLAN 数据库和 Trunk，终端/服务器端口仍在 VLAN 1。补做 A1/A2/B1/DC-01 的 access VLAN、PortFast、BPDU guard、port-security 后，核心能 ping 通 SRV-SVC，PC 也通过 DHCP 获取到地址。
2. **VLAN 99 HSRP 主备反了**：T0 检查发现 CORE-01 的 V199 优先级 100、处于 Standby，CORE-02 为 Active。在 CORE-01 的 Vlan99 配置 `priority 110` 后，7 个 HSRP 组均由 CORE-01 担任 Active，与 STP 根桥一致。
3. **EDGE-02 缺少 NAT**：首次 T5 时核心已切换到 EDGE-02，但 EDGE-02 没有 NAT，所以 `9.9.9.9` 不通。补齐 EDGE-02 的 inside/outside、NAT ACL 和 overload 后重测通过。EDGE-02 的 NAT 是备出口可用的必要条件。

## 5. Packet Tracer 限制与使用注意

| 限制 | 表现 | 应对 |
|---|---|---|
| 不支持 eBGP `neighbor ... default-originate` | 命令返回 Invalid input | 采用静态默认 + OSPF 默认注入 + 核心浮动静态备份 |
| 不支持 `default-information originate metric` | 命令返回 Invalid input | EDGE-01 使用不带 metric 的 `default-information originate`；备份由核心浮动静态路由承担 |
| 不支持静态 PAT 中的 `interface Gi0/2` | 命令无效 | 显式写公网 IP：`ip nat inside source static tcp 10.10.60.10 80 203.0.113.1 80` |
| SVI 上的 ACL 不出现在 `show running-config` / `show ip interface`，且重载后可能失效 | `show` 看到 not set 但流量已经被过滤 | 以业务流量判断；重新打开 `.pkt` 前/后需要时重新在两台核心输入三条 `ip access-group ... in` |
| 不支持 `show running-config interface Vlan30`、`show spanning-tree root` | Invalid input | 用 `show ip interface Vlan30`、`show spanning-tree vlan 10` 代替 |
| PC 无稳定可用的持续 ping | 无法自动统计丢包/恢复时间 | 手动前后 ping 验证功能；精确时间指标尚未测量 |

## 6. 尚未完成项

- T4–T6 的精确恢复时间、丢包数未计量。
- T6 的故障期间 SW-ACC-A1 `show spanning-tree vlan 10` 截图、T5 修复后的 `9.9.9.9` 成功 ping 截图尚未补；T4 的回切状态由操作者确认。
- 各设备 `show running-config` 的文本导出（`configs/`）尚待补充。

上述补强项的具体设计与执行方法见 [验收补强方案（未执行）](tests/verification-enhancement-plan.md)。
