# steel-tools 钢结构理论重量计算工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/zzb666888/steel-weights-cn?style=social)](https://github.com/zzb666888/steel-weights-cn/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/zzb666888/steel-weights-cn)](https://github.com/zzb666888/steel-weights-cn/issues)

一个零依赖的 Python 小工具，算钢结构算量里最常用的四类理论重量：
热轧 H 型钢、钢板、花纹钢板、大六角高强度螺栓连接副。
命令行能用，也能当模块 import 进自己的脚本。

## 功能

| 功能 | 口径 | 说明 |
| --- | --- | --- |
| H 型钢 | GB/T 11263-1998 | 常用规格查表（HW/HM/HN），也可按 H、B、tw、tf、r 几何计算 |
| 钢板 | GB 50500 | 不规则钢板按外接矩形面积算毛重 |
| 花纹钢板 | GB/T 3277 | 菱形/扁豆形/圆豆形理论质量表，厚 2.5–8mm |
| 螺栓连接副 | 几何体积估算 | M16–M30 大六角高强度螺栓，含螺母和两片垫圈 |

钢材密度统一取 7850 kg/m³。连接板、损耗等系数不在本工具内叠加，
由使用方按合同口径另行处理，避免重复计重。

## 安装

需要 Python 3.8+，无第三方依赖。克隆或下载后直接运行：

```bash
git clone <仓库地址>
cd steel-tools-oss
python3 steel_weights.py --help
```

## 用法

```bash
# H 型钢：规格名（可加 -l 长度，单位 m）
python3 steel_weights.py h HW200x200
python3 steel_weights.py h HN400x200 -l 6.5
# H 型钢：按尺寸 H B tw tf r（mm）
python3 steel_weights.py h 200 200 8 12 13

# 钢板毛重：长(m) 宽(m) 厚(mm)，-n 件数
python3 steel_weights.py plate 2.0 1.0 10 -n 3

# 花纹板：厚(mm) 面积(m²) 花纹（菱形/扁豆形/圆豆形）
python3 steel_weights.py checkered 5 12.5 菱形

# 螺栓连接副：直径(mm) 长度(mm)，-n 套数
python3 steel_weights.py bolt 20 60 -n 100
```

作为模块使用：

```python
from steel_weights import h_section_by_name, plate_weight, bolt_assembly_weight

print(h_section_by_name("HW200x200", length=6))   # 299.4 kg
print(plate_weight(2.0, 1.0, 10, count=3))        # 471.0 kg
print(bolt_assembly_weight(20, 60, count=100))    # 约 36.3 kg
```

## 国标依据

- GB/T 11263-1998《热轧 H 型钢和剖分 T 型钢尺寸、外形、重量及允许偏差》：
  常用规格表列理论重量，几何公式含圆角近似面积 0.858r²。
- GB 50500《建设工程工程量清单计价规范》钢板计量口径：
  不规则或多边形钢板按外接矩形面积计算。
- GB/T 3277《花纹钢板》：各花纹、各厚度的理论质量（kg/m²）。
- 大六角高强度螺栓连接副：按常用规格尺寸（对边、头高、螺母高、
  垫圈尺寸）以几何体积乘密度估算，螺纹部分按公称直径圆柱计，
  结果为估算值，精确结算以产品标准和实称/合同约定为准。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可

MIT，见 [LICENSE](LICENSE)。


## 反馈与贡献
- 试用中遇到问题：欢迎提 Issue，请附输入示例、期望结果和实际结果（注意打码客户/项目信息）。
- 想要新功能：提 Issue 说明使用场景；有代码改进欢迎 PR。
- 如果这个工具帮到了你，欢迎 Star 让更多同行看到。
