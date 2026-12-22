# -*- coding: utf-8 -*-
"""
Boots & Gloves Prompt - 靴子 + 手套提示词生成器

参考 图生提示词生图MOSS.json 里的「靴子手套提示词」子图:
原本是靠布尔开关 + 多份手写文本 + 文本索引切换来拼,这里改成下拉选项直接拼。

句式来源:
  - 大腿靴: 子图里的 "sleek thigh-high boots ... single continuous material ... pull-on style ..."
  - 雨靴:   子图里的高光模压橡胶过膝雨靴(ultra-high shaft / molded rubber / wet-look sheen)
  - HUNTER雨靴: 及膝筒长 + 靴面 HUNTER 品牌字,高光模压橡胶
  - 透明靴: 子图里的 clear thigh-high boots / transparent PVC + 彩虹折射
  - 手套:   子图 647 号节点的亮面乳胶过肘手套原句
"""

import random

from .mud_boots_prompt import COLORS


BOOT_TYPES = ("大腿靴", "雨靴", "HUNTER雨靴", "透明靴")

# 材质 -> 直接贴在靴子前面的形容词 + 第二句材质名 + 该材质独有的表面质感 / 细节句
# 参考工作流里 "waxed leather boots ... soft sheen" 的写法:只写一个材质单词模型容易忽略,
# 所以材质词紧贴靴子,再补一句只有这种材质才有的视觉特征。
# 橡胶不写 water droplets / wet,而是强调 stiff thick molded rubber、一体成型、无拉链无缝合。
# "无" 单独处理: 大腿靴保持 "a single continuous material" 的原始句式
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

FOLLOW_OUTFIT = "跟着衣服搭配"

GLOVE_PROMPT = (
    "wearing full-finger latex elbow gloves, glossy shiny latex "
    "with strong reflective highlights, extending past the elbows."
)


class BootsGlovesPrompt:
    """靴子 + 手套提示词生成器:靴型 / 颜色 / 材质 / 外衬 / 手套 全部下拉选择。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "靴子类型": (list(BOOT_TYPES), {
                    "default": "大腿靴",
                    "tooltip": "大腿靴 = 修身过膝靴；雨靴 = 高光模压橡胶过膝雨靴；HUNTER雨靴 = 及膝筒长、靴面带 HUNTER 品牌字；透明靴 = 透明 PVC 过膝靴。",
                }),
                "颜色": ([FOLLOW_OUTFIT] + list(COLORS), {
                    "default": FOLLOW_OUTFIT,
                    "tooltip": "下拉选择，带色块预览：黑色、白色排在最前；默认不写死颜色，生成 that match her outfit 跟着衣服配色。",
                }),
                "材质": (list(MATERIALS), {
                    "default": "无",
                    "tooltip": "材质词直接贴在靴子前面，并附带该材质独有的质感句：真皮 = waxed leather 柔光 + 细纹理；绒面 = soft brushed suede 哑光绒感 + 细绒纹理；橡胶 = stiff thick one-piece molded rubber 硬质一体成型，无拉链无缝合，不带水珠；闪亮漆皮 = patent leather 镜面高光；乳胶 = glossy latex 紧贴 + 亮面反光；PVC = transparent plastic PVC 透明塑胶靴方向（不追加额外句子）。无 = 不指定。底部「材质随机」打开时本项被忽略。",
                }),
                "外衬": (["无", "白色毛绒外衬"], {
                    "default": "无",
                    "tooltip": "选白色毛绒外衬会在句尾加上 featuring white fur cuffs。",
                }),
                "手套": (["有", "无"], {
                    "default": "有",
                    "tooltip": "是否附带亮面乳胶过肘手套那句提示词。",
                }),
                "材质随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "关闭",
                    "tooltip": "打开后每次调用从 真皮 / 绒面 / 橡胶 / 闪亮漆皮 / 乳胶 / PVC 里随机抽一个材质（不含「无」），上面的「材质」选项被忽略。",
                }),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("靴子提示词", "手套提示词", "合并提示词")
    FUNCTION = "generate"
    CATEGORY = "text/prompt"
    SEARCH_ALIASES = ["boots gloves", "thigh-high boots", "rain boots", "clear boots", "靴子手套"]
    DESCRIPTION = (
        "靴子 + 手套提示词生成器：可选颜色（默认跟着衣服配色）、材质（无 / 真皮 / 绒面 / 橡胶 / 闪亮漆皮 / 乳胶 / PVC，各自带独立纹理与光泽描述）、"
        "外衬（白色毛绒翻边）和靴型（大腿靴 / 雨靴 / HUNTER雨靴 / 透明靴），输出整句英文提示词，手套沿用亮面乳胶过肘写法。"
        "底部「材质随机」打开后每次调用随机抽一个材质。"
    )

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        # 材质随机开着时强制每次队列重新执行,否则 ComfyUI 会缓存上次输出
        return float("nan") if kwargs.get("材质随机") else False

    def generate(self, 靴子类型, 颜色, 材质, 外衬, 手套, 材质随机=False):
        if 材质随机:
            材质 = random.choice(RANDOM_MATERIALS)
        follows_outfit = 颜色 == FOLLOW_OUTFIT
        color_word = "" if follows_outfit else COLORS[颜色]

        material = MATERIALS[材质]
        fur = ", featuring white fur cuffs" if 外衬 == "白色毛绒外衬" else ""
        color_prefix = f"{color_word} " if color_word else ""
        match_tail = " that match her outfit," if follows_outfit else ""
        material_adj = f"{material['adjective']} " if material else ""
        finish = material["finish"] if material else "a smooth, uninterrupted surface"

        if 靴子类型 == "大腿靴":
            first = f"all girl wearing sleek {color_prefix}{material_adj}thigh-high boots{match_tail} with {finish}."
            if material:
                material_part = f"piece of {material['noun']}"
            else:
                material_part = "material"
            second = (
                f"The boots are a single continuous {material_part} from thigh to toe, pull-on style, "
                f"fully enclosing the feet, with no visible fasteners{fur}."
            )
        elif 靴子类型 == "雨靴":
            first = f"all girl wearing sleek {color_prefix}{material_adj}thigh-high rain boots{match_tail} with {finish}."
            material_noun = material["noun"] if material else "glossy molded rubber"
            second = (
                f"The boots are a single continuous piece of {material_noun} from thigh to toe, "
                f"pull-on style, fully enclosing the feet, with no visible fasteners{fur}. "
                "The seamless shaft has a wet-look sheen."
            )
        elif 靴子类型 == "HUNTER雨靴":
            first = f"all girl wearing sleek {color_prefix}{material_adj}knee-high rain boots{match_tail} with {finish}."
            material_noun = material["noun"] if material else "glossy molded rubber"
            second = (
                f"The boots are a single continuous piece of {material_noun} from knee to toe, "
                f"pull-on style, fully enclosing the feet, with no visible fasteners{fur}. "
                "The shafts are knee-high and reach the knee, "
                'with the visible brand text "HUNTER" on the boot fronts and a glossy wet-look sheen.'
            )
        else:  # 透明靴
            leading = "" if 材质 == "PVC" else "transparent "
            first = f"all girl wearing sleek {color_prefix}{leading}{material_adj}thigh-high boots{match_tail} with {finish}."
            if material:
                material_noun = "transparent PVC" if 材质 == "PVC" else material["noun"]
            else:
                material_noun = "transparent PVC"
            second = (
                f"The boots are a single continuous piece of {material_noun} from thigh to toe, "
                f"pull-on style, fully enclosing the feet, with no visible fasteners{fur}. "
                "The see-through shaft creates subtle rainbow refractions and sparkling highlights."
            )

        if material and material["detail"]:
            second += f" {material['detail']}"

        boots = f"{first} {second}"
        glove_text = GLOVE_PROMPT if 手套 == "有" else ""
        if glove_text:
            combined = f"{boots} {glove_text[0].upper()}{glove_text[1:]}"
        else:
            combined = boots
        return (boots, glove_text, combined)


NODE_CLASS_MAPPINGS = {
    "BootsGlovesPrompt": BootsGlovesPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "BootsGlovesPrompt": "👢 靴子手套提示词生成器",
}
