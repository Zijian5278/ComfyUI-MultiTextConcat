# -*- coding: utf-8 -*-
"""
Boots & Gloves Prompt 和 Mud Boots Prompt 共用的材质库

材质 -> 直接贴在靴子前面的形容词 + 第二句材质名 + 该材质独有的表面质感 / 细节句
参考工作流里 "waxed leather boots ... soft sheen" 的写法:只写一个材质单词模型容易忽略,
所以材质词紧贴靴子,再补一句只有这种材质才有的视觉特征。
橡胶不写 water droplets / wet,而是强调 stiff thick molded rubber、一体成型、无拉链无缝合。
PVC 走透明塑胶靴方向,不追加额外句。
"无" 单独处理: 大腿靴保持 "a single continuous material" 的原始句式

手套也共用这套材质: GLOVE_MATERIALS 把每个选项映射成带厚度的材质形容词,
手套提示词用 thick / opaque / full-finger / fully covering the hands 强调材质厚实、整只手被包住,
同时不出现 nail / claw 等词,避免模型在手套外面画出指甲。靴子材质为 "无" 时手套兜底用厚亮面乳胶。
"""

MATERIALS = {
    "无": None,
    "真皮": {
        "adjective": "waxed leather",
        "noun": "genuine waxed leather",
        "finish": "a soft leather sheen, fine natural grain and a smooth, uninterrupted surface",
        "detail": "The waxed leather has a soft, understated sheen and a fine natural grain.",
    },
    "绒面": {
        "adjective": "soft brushed suede",
        "noun": "genuine suede",
        "finish": "a soft matte finish, a velvety napped texture and a smooth, uninterrupted surface",
        "detail": "The suede has a soft, napped velvet-like surface with a diffused matte sheen and subtle tonal shading.",
    },
    "玻璃": {
        "adjective": "transparent clear glass",
        "noun": "clear glass",
        "finish": "a crystal-clear transparent look, crisp glassy reflections and sharp refractions, with a smooth, uninterrupted surface",
        "detail": "The transparent glass is hard and smooth, with bright glass reflections, crisp refracted light and subtle rainbow highlights along the edges.",
    },
    "橡胶": {
        "adjective": "glossy molded rubber",
        "noun": "hard molded rubber",
        "finish": "a stiff, thick one-piece construction that holds a straight rigid shaft without any folds, with bright specular highlights and a smooth, uninterrupted surface",
        "detail": "The seamless one-piece rubber construction has no seams, no stitches, no zippers, no laces and no visible fasteners; the thick glossy rubber is stiff enough to keep the shaft straight and crease-free, like classic hard molded rain boots.",
    },
    "闪亮漆皮": {
        "adjective": "shiny patent leather",
        "noun": "patent leather",
        "finish": "a mirror-like shine, sharp specular highlights and a smooth, uninterrupted surface",
        "detail": "The patent leather has an ultra-glossy, almost mirror-like shine with crisp bright reflections.",
    },
    "亚光漆皮": {
        "adjective": "matte patent leather",
        "noun": "matte patent leather",
        "finish": "a soft, diffused low-gloss sheen and a sleek lacquered surface",
        "detail": "The matte patent leather has a sleek lacquered finish with a soft, understated luster and gentle diffused highlights.",
    },
    "乳胶": {
        "adjective": "glossy latex",
        "noun": "latex",
        "finish": "a skin-tight fit, bright rubbery highlights and a smooth, uninterrupted surface",
        "detail": "The glossy latex hugs her legs tightly like a second skin and shows bright rubbery highlights.",
    },
    "PVC": {
        "adjective": "transparent plastic PVC",
        "noun": "transparent PVC",
        "finish": "a glassy plastic shine, a see-through translucent look and a smooth, uninterrupted surface",
        "detail": "",
    },
}

# 材质随机时从具体材质里抽,"无"不算材质
RANDOM_MATERIALS = tuple(name for name in MATERIALS if name != "无")

# 手套模式=原句 时固定输出的原版亮面乳胶手套句
ORIGINAL_GLOVE_PROMPT = (
    "wearing full-finger latex elbow gloves, glossy shiny latex "
    "with strong reflective highlights, extending past the elbows."
)

# 手套跟靴子同材质: 统一加 thick 强调厚度; 不透明材质再加 opaque, 避免指甲形状透出来
GLOVE_MATERIALS = {
    "无": "thick opaque glossy latex",
    "真皮": "thick opaque waxed leather",
    "绒面": "thick opaque soft brushed suede",
    "玻璃": "thick transparent clear glass",
    "橡胶": "thick opaque glossy molded rubber",
    "闪亮漆皮": "thick opaque shiny patent leather",
    "亚光漆皮": "thick opaque matte patent leather",
    "乳胶": "thick opaque glossy latex",
    "PVC": "thick transparent PVC",
}


def glove_prompt(material_name, color_text="", matching=False):
    """简化的过肘手套句: 厚实同靴子材质 + full-finger + 整只手包覆 + 过肘长度,不出现指甲词。"""
    material_adj = GLOVE_MATERIALS[material_name]
    color_prefix = f"{color_text} " if color_text else ""
    lead = "matching " if matching and not color_prefix else ""
    return (
        f"wearing {lead}{color_prefix}{material_adj} full-finger elbow gloves, "
        "fully covering the hands, extending past the elbows."
    )
