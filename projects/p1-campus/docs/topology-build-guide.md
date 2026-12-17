# P1 · Packet Tracer 拓扑搭建手册

**阶段目标**：只搭物理拓扑——放设备、改显示名、按端口连线。**本阶段不配置 IOS，不配 IP。**

**完成标准**：21 台设备、26 条链路；链路两端端口与下表一致；保存 `.pkt` 并截图。

---

## 0. 准备工作

1. 打开 Packet Tracer，新建空白文件。
2. 建议按从上到下的层次摆放设备：
   - 顶部：R-ISP-01、R-ISP-02、EXT-PC
   - 第二层：R-EDGE-01、R-EDGE-02
   - 中间：SW-CORE-01、SW-CORE-02
   - 下面：SW-ACC-A1、SW-ACC-A2、SW-DC-01、SW-ACC-B1
   - 最下面：PC、Server、MGMT-PC
3. 修改设备显示名：单击设备 → **Config** 标签 → **Display Name**，改成下表中的名字。
   - Display Name 只是画布上的标签；IOS 的 `hostname` 等下一阶段再配。

## 1. 放置设备（共 21 台）

在左下角选择设备类别：

| 类别 | PT 路径 | 型号 | 显示名与数量 |
|---|---|---|---|
| 核心交换 | Network Devices → Switches | 3560-24PS | SW-CORE-01、SW-CORE-02（2 台） |
| 接入交换 | Network Devices → Switches | 2960-24TT | SW-ACC-A1、SW-ACC-A2、SW-ACC-B1、SW-DC-01（4 台） |
| 出口路由器 | Network Devices → Routers | 2911 | R-EDGE-01、R-EDGE-02（2 台） |
| 模拟 ISP | Network Devices → Routers | 2911 | R-ISP-01、R-ISP-02（2 台） |
| PC | End Devices → End Devices | PC-PT | R&D-PC1、R&D-PC2、Office-PC1、Office-PC2、Sales-PC1、Guest-PC1、MGMT-PC、EXT-PC（8 台） |
| 服务器 | End Devices → End Devices | Server-PT | SRV-SVC、SRV-FILE、SRV-WEB（3 台） |

> 如果没有 3560-24PS，先用 3650-24PS 或其它三层交换机替代，并记录实际端口名；不要擅自改拓扑结构。

## 2. 连线规则

- **交换机 ↔ 交换机**：Copper Cross-Over（交叉线）
- **路由器 ↔ 路由器**：Copper Cross-Over（交叉线）
- **交换机 ↔ 路由器**：Copper Straight-Through（直通线）
- **交换机 ↔ PC/服务器**：Copper Straight-Through（直通线）
- **路由器 ↔ PC**：Copper Straight-Through（直通线）

操作步骤：

1. 点左下角 **Connections**（闪电图标）；
2. 选择对应线缆类型；
3. 单击一端设备，弹出接口列表后选择指定端口；
4. 再单击另一端设备，选择指定端口；
5. 连错时选中链路按 Delete 删除，或右键链路 → Delete，然后重连。

**重要**：不要使用“自动选择连接类型”连线，否则 PT 会自动分配端口，可能与本设计不一致。若你使用了自动连线，请把实际端口记录并发给教练，统一更新设计文档。

## 3. 网络设备连线（16 条）

### 3.1 核心互联

| 链路 | 一端 | 另一端 | 线缆 |
|---|---|---|---|
| L1 | SW-CORE-01 Fa0/1 | SW-CORE-02 Fa0/1 | 交叉线 |

### 3.2 接入双上联（Trunk，8 条）

| 链路 | 接入端 | 核心端 | 线缆 |
|---|---|---|---|
| T1 | SW-ACC-A1 Gi0/1 | SW-CORE-01 Fa0/4 | 交叉线 |
| T2 | SW-ACC-A1 Gi0/2 | SW-CORE-02 Fa0/4 | 交叉线 |
| T3 | SW-ACC-A2 Gi0/1 | SW-CORE-01 Fa0/5 | 交叉线 |
| T4 | SW-ACC-A2 Gi0/2 | SW-CORE-02 Fa0/5 | 交叉线 |
| T5 | SW-ACC-B1 Gi0/1 | SW-CORE-01 Fa0/6 | 交叉线 |
| T6 | SW-ACC-B1 Gi0/2 | SW-CORE-02 Fa0/6 | 交叉线 |
| T7 | SW-DC-01 Gi0/1 | SW-CORE-01 Fa0/7 | 交叉线 |
| T8 | SW-DC-01 Gi0/2 | SW-CORE-02 Fa0/7 | 交叉线 |

### 3.3 核心 ↔ 出口（4 条）

| 链路 | 核心端 | 出口端 | 线缆 |
|---|---|---|---|
| L2 | SW-CORE-01 Fa0/2 | R-EDGE-01 Gi0/0 | 直通线 |
| L3 | SW-CORE-02 Fa0/2 | R-EDGE-01 Gi0/1 | 直通线 |
| L4 | SW-CORE-01 Fa0/3 | R-EDGE-02 Gi0/0 | 直通线 |
| L5 | SW-CORE-02 Fa0/3 | R-EDGE-02 Gi0/1 | 直通线 |

### 3.4 出口 ↔ ISP、ISP ↔ 外部 PC（3 条）

| 链路 | 一端 | 另一端 | 线缆 |
|---|---|---|---|
| L6 | R-EDGE-01 Gi0/2 | R-ISP-01 Gi0/0 | 交叉线 |
| L7 | R-EDGE-02 Gi0/2 | R-ISP-02 Gi0/0 | 交叉线 |
| L8 | R-ISP-01 Gi0/1 | EXT-PC Fa0 | 直通线 |

## 4. 终端接入（10 条，全部直通线）

| 交换机端口 | 终端 | 终端接口 |
|---|---|---|
| SW-ACC-A1 Fa0/1 | R&D-PC1 | Fa0 |
| SW-ACC-A1 Fa0/2 | R&D-PC2 | Fa0 |
| SW-ACC-A2 Fa0/1 | Sales-PC1 | Fa0 |
| SW-ACC-A2 Fa0/2 | Guest-PC1 | Fa0 |
| SW-ACC-B1 Fa0/1 | Office-PC1 | Fa0 |
| SW-ACC-B1 Fa0/2 | Office-PC2 | Fa0 |
| SW-ACC-B1 Fa0/3 | MGMT-PC | Fa0 |
| SW-DC-01 Fa0/1 | SRV-SVC | Fa0 |
| SW-DC-01 Fa0/2 | SRV-FILE | Fa0 |
| SW-DC-01 Fa0/3 | SRV-WEB | Fa0 |

> 终端接口名称以 PT 实际显示为准（PC-PT / Server-PT 通常为 FastEthernet0）。

## 5. 检查清单

- [ ] 设备总数 = 21 台（10 台网络/ISP 设备 + 11 台终端/服务器）
- [ ] 链路总数 = 26 条（网络 16 条 + 终端 10 条）
- [ ] 每台核心的 Fa0/1–Fa0/7 都已使用（核心 2 台各 7 条链路）
- [ ] 每台接入交换机的 Gi0/1、Gi0/2 分别连到两台核心
- [ ] 每台出口路由器的 Gi0/0、Gi0/1 连到两台核心，Gi0/2 连到对应 ISP
- [ ] 链路两端端口与上表一致（如不一致，记录实际端口）
- [ ] 等待数秒，链路指示灯没有因错线/错口持续显示红色
  - 绿色/橙色是正常的（STP 尚未配置或正在收敛时可能为橙色）

## 6. 保存与截图

1. 保存拓扑：**File → Save As**，路径：
   `C:\Users\15866\Documents\deepseek-harness\default-workspace\netops-portfolio\projects\p1-campus\p1-campus.pkt`
2. 用 `Win + Shift + S` 截图，保存为：
   `projects\p1-campus\design\topology-pt.png`
   - **不要覆盖** `design/topology.png`（那是逻辑设计图），新增一张 PT 截图即可。
3. 可选提交：

```powershell
git add -A
git commit -m "feat(p1): build PT topology"
```

## 7. 完成后回执

告诉教练：

- 拓扑是否搭完，贴一张 `topology-pt.png` 截图；
- 有没有设备型号/端口与本表不一致的地方；
- 有没有连线后持续红灯的链路；
- 记录你在设计中发现的待改问题。

确认后进入下一阶段：**VLAN / Trunk / STP 配置（M02）**。
