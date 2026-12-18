# M02-1 · 交换机基础配置 + VLAN + STP 根桥

**目标**：8 台交换机的基础配置正确、VLAN 已在本地创建、STP 运行 rapid-pvst、核心根桥优先级已配置。

**本关不碰**：Trunk、接入端口、管理 SVI、HSRP、OSPF、NAT、ACL。这些在后续关卡完成。

**预计**：30–45 分钟

---

## 0. 开始前

1. 打开 `projects/p1-campus/p1-campus.pkt`，先 `Ctrl+S` 保存一次。
2. 对照 `projects/p1-campus/design/design.md` 的 §2、§4。
3. 建议先只做 **SW-CORE-01**，验证 `show vlan brief` 正常后，再做 CORE-02 和 4 台接入交换机；避免复制错误后全网返工。

## 1. 统一基础配置（8 台交换机都要做）

进入特权模式后执行（**把 hostname 改成对应设备名**）：

```text
enable
configure terminal
hostname SW-CORE-01
enable secret Lab@123
service password-encryption
banner motd #Authorized access only. Lab device.#
no ip domain-lookup
vtp mode transparent
spanning-tree mode rapid-pvst
line console 0
 password Lab@123
 login
 exit
line vty 0 4
 password Lab@123
 login
 exit
end
write memory
```

说明：

- 主机名必须与显示名一致：`SW-CORE-01/02`、`SW-ACC-A1/A2/B1`、`SW-DC-01`。
- `Lab@123` 仅用于实验，不要用真实密码；8 台设备统一即可。
- `vtp mode transparent` 防止 VLAN 被错误传播；VLAN 要在每台交换机本地创建。
- `spanning-tree mode rapid-pvst` 是后续根桥与快速收敛的基础。
- 如果任何一条命令报错，先停下，把完整输出发我，不要继续往后配。

## 2. 创建 VLAN（按设备创建对应子集）

VLAN 列表：

| VLAN | 名称 |
|---|---|
| 10 | R&D |
| 20 | Office |
| 30 | Sales |
| 40 | Guest |
| 50 | Server |
| 60 | DMZ |
| 99 | MGMT |

各设备需要创建的 VLAN：

| 设备 | 需要创建的 VLAN |
|---|---|
| SW-CORE-01、SW-CORE-02 | 10、20、30、40、50、60、99（全部） |
| SW-ACC-A1 | 10、99 |
| SW-ACC-A2 | 30、40、99 |
| SW-ACC-B1 | 20、99 |
| SW-DC-01 | 50、60、99 |

核心交换机示例（完整 7 个）：

```text
enable
configure terminal
vlan 10
 name R&D
vlan 20
 name Office
vlan 30
 name Sales
vlan 40
 name Guest
vlan 50
 name Server
vlan 60
 name DMZ
vlan 99
 name MGMT
exit
end
write memory
```

- 接入交换机只创建“各自需要”的 VLAN，不要照抄全部 7 个。
- 如果 `name R&D` 中的 `&` 在你的 PT 中报错，把 VLAN 10 统一改成 `RD`（4 台相关设备保持一致即可）。
- 创建完成后执行 `show vlan brief`，确认 VLAN ID 与名称存在。

## 3. STP 根桥（只在两台核心上）

**SW-CORE-01**：

```text
enable
configure terminal
spanning-tree vlan 10,20,30,40,50,60,99 root primary
end
write memory
```

**SW-CORE-02**：

```text
enable
configure terminal
spanning-tree vlan 10,20,30,40,50,60,99 root secondary
end
write memory
```

- 接入交换机不配置根桥。
- 后续 HSRP 会把 CORE-01 设为 Active、CORE-02 设为 Standby，与这里“CORE-01 根桥、CORE-02 备份根桥”一致。

## 4. 验证

在**每台交换机**上执行：

```text
show vlan brief
show vtp status
show spanning-tree summary
```

在两台核心上额外执行（任选一个 VLAN，如 10）：

```text
show spanning-tree vlan 10
```

期望：

- `show vlan brief` 能看到本设备应创建的 VLAN（ACTIVE）。
- `show vtp status` 显示 VTP mode = Transparent。
- `show spanning-tree summary` 显示 Rapid-PVST。
- CORE-01 是 VLAN 10/20/30/40/50/60/99 的根桥，CORE-02 是备用根桥（尚未接 Trunk，部分 VLAN 可能尚无活动端口，属正常）。

## 5. 回执

完成后回我：

1. 说“**M02-1 完成**”；
2. 发一张 CORE-01 的 `show vlan brief` + `show spanning-tree summary` 截图，以及一张任意接入交换机的 `show vlan brief` 截图；
3. 如果 `name R&D`、VTP 或 STP 命令有报错，贴完整报错；
4. 告诉我：端口是手动按手册选的，还是自动连线的（做 M02-2 Trunk 前必须确认）。

可以用下面的命令保存进度：

```powershell
git add -A
git commit -m "feat(p1): configure switch basics, VLANs and STP root"
```

> 下一关 M02-2：Trunk 双上联 + 接入口 PortFast / BPDU guard / port-security + 未用端口 shutdown。
