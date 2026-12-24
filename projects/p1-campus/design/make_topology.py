"""Generate the P1 campus logical topology diagram (draft).

Run with any Python that has Pillow installed:
    python make_topology.py
Outputs topology.png next to this script.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


W, H = 1700, 1200
OUT = Path(__file__).with_name("topology.png")

REG = r"C:\Windows\Fonts\msyh.ttc"
BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

INK = "#111827"
SUB = "#4b5563"
# Layer colours
LAYER = {
    "core": ("#dbeafe", "#1d4ed8"),
    "access": ("#dcfce7", "#15803d"),
    "edge": ("#ffedd5", "#c2410c"),
    "isp": ("#f3f4f6", "#4b5563"),
    "endpoint": ("#ffffff", "#9ca3af"),
    "external": ("#fef9c3", "#a16207"),
}
# Link colours
L3 = "#ea580c"
TRUNK = "#16a34a"
ISP_LINK = "#dc2626"
ACCESS = "#9ca3af"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = BOLD if bold else REG
    return ImageFont.truetype(path, size)


def text_h(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[3] - box[1]


def text_w(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> int:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def centered_text(draw, cx, top, text, fnt, fill):
    w = text_w(draw, text, fnt)
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((cx - w / 2 - box[0], top - box[1]), text, font=fnt, fill=fill)
    return box[3] - box[1]


def draw_box(draw, name, boxes, specs):
    x, y, w, h, layer = boxes[name]
    title, sub = specs[name]
    fill, outline = LAYER[layer]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=fill, outline=outline, width=2)

    tfont = font(12 if layer in ("endpoint", "external") else 15, bold=True)
    sfont = font(10 if layer in ("endpoint", "external") else 11)
    lines = [(title, tfont, INK)]
    for part in sub.split("\n"):
        if part:
            lines.append((part, sfont, SUB))
    gap = 2
    total = sum(text_h(draw, t, f) for t, f, _ in lines) + gap * (len(lines) - 1)
    cy = y + (h - total) / 2
    for text, fnt, color in lines:
        lh = centered_text(draw, x + w / 2, cy, text, fnt, color)
        cy += lh + gap


def main() -> None:
    img = Image.new("RGB", (W, H), "#ffffff")
    draw = ImageDraw.Draw(img)

    # name: (x, y, width, height, layer)
    boxes = {
        "R-ISP-01": (640, 105, 190, 80, "isp"),
        "R-ISP-02": (1380, 105, 190, 80, "isp"),
        "EXT-PC": (410, 120, 140, 54, "external"),
        "R-EDGE-01": (630, 345, 190, 72, "edge"),
        "R-EDGE-02": (1370, 345, 190, 72, "edge"),
        "SW-CORE-01": (560, 590, 190, 78, "core"),
        "SW-CORE-02": (1220, 590, 190, 78, "core"),
        "SW-ACC-A1": (150, 880, 190, 72, "access"),
        "SW-ACC-A2": (400, 880, 190, 72, "access"),
        "SW-DC-01": (800, 880, 190, 72, "access"),
        "SW-ACC-B1": (1350, 880, 190, 72, "access"),
        "R&D-PC1": (80, 1062, 130, 58, "endpoint"),
        "R&D-PC2": (230, 1062, 130, 58, "endpoint"),
        "Sales-PC1": (380, 1062, 130, 58, "endpoint"),
        "Guest-PC1": (530, 1062, 130, 58, "endpoint"),
        "SRV-SVC": (680, 1062, 130, 58, "endpoint"),
        "SRV-FILE": (830, 1062, 130, 58, "endpoint"),
        "SRV-WEB": (980, 1062, 130, 58, "endpoint"),
        "Office-PC1": (1160, 1062, 130, 58, "endpoint"),
        "Office-PC2": (1310, 1062, 130, 58, "endpoint"),
        "MGMT-PC": (1460, 1062, 130, 58, "endpoint"),
    }

    specs = {
        "R-ISP-01": ("R-ISP-01", "ISP-01 · Lo0 8.8.8.8/32"),
        "R-ISP-02": ("R-ISP-02", "ISP-02 · Lo0 9.9.9.9/32"),
        "EXT-PC": ("EXT-PC", "198.51.100.65/26"),
        "R-EDGE-01": ("R-EDGE-01", "主出口 · 静态默认 · NAT"),
        "R-EDGE-02": ("R-EDGE-02", "备用出口 · 静态默认 · NAT"),
        "SW-CORE-01": ("SW-CORE-01", "三层核心 · HSRP Active"),
        "SW-CORE-02": ("SW-CORE-02", "三层核心 · HSRP Standby"),
        "SW-ACC-A1": ("SW-ACC-A1", "VLAN 10 · 研发"),
        "SW-ACC-A2": ("SW-ACC-A2", "VLAN 30/40 · 销售/访客"),
        "SW-DC-01": ("SW-DC-01", "VLAN 50/60 · 服务器/DMZ"),
        "SW-ACC-B1": ("SW-ACC-B1", "VLAN 20/99 · 办公/管理"),
        "R&D-PC1": ("R&D-PC1", "DHCP"),
        "R&D-PC2": ("R&D-PC2", "DHCP"),
        "Sales-PC1": ("Sales-PC1", "DHCP"),
        "Guest-PC1": ("Guest-PC1", "DHCP"),
        "SRV-SVC": ("SRV-SVC", "DHCP/DNS\n10.10.50.10"),
        "SRV-FILE": ("SRV-FILE", "10.10.50.20"),
        "SRV-WEB": ("SRV-WEB", "10.10.60.10"),
        "Office-PC1": ("Office-PC1", "DHCP"),
        "Office-PC2": ("Office-PC2", "DHCP"),
        "MGMT-PC": ("MGMT-PC", "10.10.99.10"),
    }

    def line(a, b, color, width):
        draw.line([a, b], fill=color, width=width)

    # External PC / ISP side
    line((550, 147), (640, 147), ACCESS, 2)
    # Edge - ISP (static default)
    line((735, 345), (735, 185), ISP_LINK, 3)
    line((1465, 345), (1475, 185), ISP_LINK, 3)
    # Edge - cores (L3 / OSPF)
    line((680, 417), (600, 590), L3, 3)
    line((780, 417), (1260, 590), L3, 3)
    line((1420, 417), (710, 590), L3, 3)
    line((1520, 417), (1370, 590), L3, 3)
    # Core - core (L3 / OSPF)
    line((750, 629), (1220, 629), L3, 3)

    # Access - cores (trunks, dual uplink)
    trunks = [
        ((220, 880), (580, 668)),
        ((270, 880), (1240, 668)),
        ((470, 880), (620, 668)),
        ((520, 880), (1290, 668)),
        ((865, 880), (670, 668)),
        ((915, 880), (1330, 668)),
        ((1420, 880), (710, 668)),
        ((1465, 880), (1380, 668)),
    ]
    for a, b in trunks:
        line(a, b, TRUNK, 2)

    # Access - endpoints
    for a, b in [
        ((215, 952), (145, 1062)),
        ((275, 952), (295, 1062)),
        ((465, 952), (445, 1062)),
        ((525, 952), (595, 1062)),
        ((850, 952), (745, 1062)),
        ((895, 952), (895, 1062)),
        ((940, 952), (1045, 1062)),
        ((1410, 952), (1225, 1062)),
        ((1445, 952), (1375, 1062)),
        ((1480, 952), (1525, 1062)),
    ]:
        line(a, b, ACCESS, 2)

    for name in boxes:
        draw_box(draw, name, boxes, specs)

    # Title
    draw.text((44, 24), "云川科技园区网 · 逻辑拓扑", font=font(28, bold=True), fill=INK)
    draw.text((46, 66), "v0.2 · 双核心 / 双出口 / 接入双上联 / OSPF Area 0", font=font(14), fill=SUB)

    # Legend
    lx1, lx2 = 1040, 1350
    legend = [
        ("三层互联（OSPF）", L3, lx1, 38),
        ("ISP 出口链路", ISP_LINK, lx2, 38),
        ("Trunk 双上联", TRUNK, lx1, 68),
        ("终端接入", ACCESS, lx2, 68),
    ]
    lf = font(12)
    for text, color, x, y in legend:
        draw.line([(x, y + 9), (x + 34, y + 9)], fill=color, width=4)
        draw.text((x + 42, y), text, font=lf, fill=SUB)

    # Footer
    footer = (
        "8 台网络设备（不含 ISP / 终端）；CORE-01 = HSRP Active + STP Root；"
        "双 ISP 主备；DMZ Web 由 EDGE-01 静态端口映射发布"
    )
    draw.text((46, 1153), footer, font=font(13), fill=SUB)

    img.save(OUT, "PNG", optimize=True)
    print(f"saved {OUT} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
