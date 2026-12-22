# -*- coding: utf-8 -*-
"""
Boots & Gloves Prompt 和 Mud Boots Prompt 共用的材质库

材质 -> 直接贴在靴子前面的形容词 + 第二句材质名 + 该材质独有的表面质感 / 细节句
参考工作流里 "waxed leather boots ... soft sheen" 的写法:只写一个材质单词模型容易忽略,
所以材质词紧贴靴子,再补一句只有这种材质才有的视觉特征。
橡胶不写 water droplets / wet,而是强调 stiff thick molded rubber、一体成型、无拉链无缝合。
PVC 走透明塑胶靴方向,不追加额外句。
"无" 单独处理: 大腿靴保持 "a single continuous material" 的原始句式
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
