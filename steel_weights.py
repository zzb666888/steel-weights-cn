#!/usr/bin/env python3
"""钢结构理论重量计算工具。

依据（计算口径，结算以合同约定和标准原文为准）：
- 热轧 H 型钢：GB/T 11263-1998 截面几何，钢材密度 7850 kg/m3。
- 钢板：GB 50500 工程量计算口径，不规则钢板按外接矩形面积计算毛重。
- 花纹钢板：GB/T 3277 理论质量表（菱形/扁豆形/圆豆形）。
- 大六角高强度螺栓连接副：按螺栓头、螺杆、螺母、两片垫圈的
  几何体积乘密度估算（M16-M30 常用规格尺寸）。

无第三方依赖，Python 3.8+。
"""
import argparse
import math
import sys

DENSITY = 7850.0  # kg/m3


def h_section_weight(height, width, web, flange, radius=0.0, length=1.0):
    """H 型钢重量 kg。尺寸 mm，length m。

    截面积 A = web*(H-2*flange) + 2*width*flange + 0.858*radius^2
    （0.858r^2 为四处圆角的近似面积，radius=0 时不计圆角）。
    """
    _positive(height=height, width=width, web=web, flange=flange, length=length)
    if radius < 0:
        raise ValueError("radius 不能为负")
    if 2 * flange >= height:
        raise ValueError("翼缘厚度过大：2*flange 必须小于 height")
    area_mm2 = web * (height - 2 * flange) + 2 * width * flange + 0.858 * radius ** 2
    return area_mm2 * 1e-6 * length * DENSITY


# GB/T 11263 常用规格：名称 -> (H, B, tw, tf, r, 表列理论重量 kg/m)
H_SECTIONS = {
    "HW100x100": (100, 100, 6, 8, 10, 17.2),
    "HW150x150": (150, 150, 7, 10, 13, 31.9),
    "HW200x200": (200, 200, 8, 12, 13, 49.9),
    "HW250x250": (250, 250, 9, 14, 16, 72.4),
    "HW300x300": (300, 300, 10, 15, 18, 94.0),
    "HM200x150": (194, 150, 6, 9, 13, 30.6),
    "HM300x200": (294, 200, 8, 12, 18, 57.3),
    "HM400x300": (390, 300, 10, 16, 20, 107.0),
    "HN200x100": (198, 99, 4.5, 7, 13, 18.2),
    "HN300x150": (298, 149, 5.5, 8, 13, 32.0),
    "HN400x200": (396, 199, 7, 11, 16, 56.1),
    "HN500x200": (496, 199, 9, 14, 20, 79.5),
    "HN600x200": (596, 199, 10, 15, 24, 92.4),
}


def h_section_by_name(name, length=1.0):
    """按常用规格名查表列理论重量 kg（length m）。"""
    key = name.strip().upper().replace("×", "x").replace("*", "x").replace("X", "x")
    # 允许只写尺寸部分时按 HW/HM/HN 顺序匹配
    if key not in H_SECTIONS:
        for cand in H_SECTIONS:
            if cand[2:] == key:
                key = cand
                break
    if key not in H_SECTIONS:
        raise ValueError(f"未知规格 {name!r}，可用: {', '.join(sorted(H_SECTIONS))}")
    _positive(length=length)
    return H_SECTIONS[key][5] * length


def plate_weight(length_m, width_m, thickness_mm, count=1):
    """钢板毛重 kg：外接矩形长*宽*厚*密度（GB 50500 口径）。"""
    _positive(length_m=length_m, width_m=width_m, thickness_mm=thickness_mm, count=count)
    return length_m * width_m * (thickness_mm / 1000.0) * DENSITY * count


# GB/T 3277 花纹钢板理论质量 kg/m2：厚度 -> {花纹: 理论质量}
CHECKERED_PLATE = {
    2.5: {"菱形": 21.6, "扁豆形": 21.3, "圆豆形": 21.1},
    3.0: {"菱形": 25.6, "扁豆形": 24.4, "圆豆形": 24.3},
    3.5: {"菱形": 29.5, "扁豆形": 28.4, "圆豆形": 28.3},
    4.0: {"菱形": 33.4, "扁豆形": 32.4, "圆豆形": 32.3},
    4.5: {"菱形": 37.3, "扁豆形": 36.4, "圆豆形": 36.2},
    5.0: {"菱形": 42.3, "扁豆形": 40.5, "圆豆形": 40.2},
    5.5: {"菱形": 46.2, "扁豆形": 44.3, "圆豆形": 44.1},
    6.0: {"菱形": 50.1, "扁豆形": 48.4, "圆豆形": 48.1},
    7.0: {"菱形": 59.0, "扁豆形": 52.6, "圆豆形": 52.4},
    8.0: {"菱形": 66.8, "扁豆形": 56.4, "圆豆形": 56.2},
}


def checkered_plate_weight(thickness_mm, area_m2=1.0, pattern="菱形"):
    """花纹钢板重量 kg，按 GB/T 3277 理论质量表。"""
    _positive(area_m2=area_m2)
    t = float(thickness_mm)
    if t not in CHECKERED_PLATE:
        raise ValueError(f"厚度 {thickness_mm} 不在表内，可用: {sorted(CHECKERED_PLATE)}")
    if pattern not in CHECKERED_PLATE[t]:
        raise ValueError(f"花纹 {pattern!r} 不可用，可选: {list(CHECKERED_PLATE[t])}")
    return CHECKERED_PLATE[t][pattern] * area_m2


# 大六角高强度螺栓连接副常用尺寸 mm：
# 直径 -> (对边 s, 头高 k, 螺母高 m, 垫圈外径, 垫圈孔径, 垫圈厚)
BOLT_SPECS = {
    16: (27, 10, 16, 30, 17, 3),
    20: (32, 13, 20, 37, 21, 3),
    22: (36, 14, 22, 39, 23, 3),
    24: (41, 15, 24, 44, 25, 4),
    27: (46, 17, 27, 50, 28, 4),
    30: (50, 19, 30, 56, 31, 4),
}


def bolt_assembly_weight(diameter, length, count=1):
    """一套大六角高强度螺栓连接副重量 kg（螺栓+螺母+2 垫圈）。

    diameter/length mm。几何体积估算：六角头与螺母按六棱柱
    减螺纹孔，螺杆按圆柱，垫圈按圆环。
    """
    d = int(diameter)
    if d not in BOLT_SPECS:
        raise ValueError(f"直径 M{diameter} 不在表内，可用: {[f'M{k}' for k in BOLT_SPECS]}")
    _positive(length=length, count=count)
    s, k, m, washer_od, washer_id, washer_t = BOLT_SPECS[d]
    hex_area = 0.866 * s * s
    hole_area = math.pi / 4 * d * d
    head_vol = hex_area * k
    shank_vol = hole_area * length
    nut_vol = (hex_area - hole_area) * m
    washer_vol = math.pi / 4 * (washer_od ** 2 - washer_id ** 2) * washer_t
    total_mm3 = head_vol + shank_vol + nut_vol + 2 * washer_vol
    return total_mm3 * 1e-9 * DENSITY * count


def _positive(**kwargs):
    for name, value in kwargs.items():
        if value is None or float(value) <= 0:
            raise ValueError(f"{name} 必须为正数，得到 {value!r}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="钢结构理论重量计算")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("h", help="H 型钢：规格名或 H B tw tf [r]")
    p.add_argument("spec", nargs="+", help="如 HW200x200，或 200 200 8 12 13")
    p.add_argument("-l", "--length", type=float, default=1.0, help="长度 m")

    p = sub.add_parser("plate", help="钢板毛重：长m 宽m 厚mm")
    p.add_argument("length", type=float)
    p.add_argument("width", type=float)
    p.add_argument("thickness", type=float)
    p.add_argument("-n", "--count", type=int, default=1)

    p = sub.add_parser("checkered", help="花纹板：厚mm [面积m2] [花纹]")
    p.add_argument("thickness", type=float)
    p.add_argument("area", type=float, nargs="?", default=1.0)
    p.add_argument("pattern", nargs="?", default="菱形")

    p = sub.add_parser("bolt", help="螺栓连接副：直径mm 长度mm")
    p.add_argument("diameter", type=int)
    p.add_argument("length", type=float)
    p.add_argument("-n", "--count", type=int, default=1)

    args = parser.parse_args(argv)
    try:
        if args.cmd == "h":
            if len(args.spec) == 1 and not args.spec[0][0].isdigit():
                w = h_section_by_name(args.spec[0], args.length)
            else:
                nums = [float(x) for x in args.spec]
                if len(nums) not in (4, 5):
                    parser.error("h 需要规格名，或 H B tw tf [r] 四/五个数")
                w = h_section_weight(*nums, length=args.length)
        elif args.cmd == "plate":
            w = plate_weight(args.length, args.width, args.thickness, args.count)
        elif args.cmd == "checkered":
            w = checkered_plate_weight(args.thickness, args.area, args.pattern)
        else:
            w = bolt_assembly_weight(args.diameter, args.length, args.count)
    except ValueError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2
    print(f"{w:.3f} kg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
