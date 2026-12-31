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
  - 骑士靴: 大腿靴筒长 + 现实世界马术/街头风 riding boots 的圆头厚底特征,不写西幻盔甲
  - 手套:   默认 = 用户最初给的亮面乳胶手套原句; 跟随材质 = 颜色 + 跟靴子同材质 + elbow gloves + 过肘
"""

import random

from .boot_materials import MATERIALS, ORIGINAL_GLOVE_PROMPT, RANDOM_MATERIALS, glove_prompt
from .mud_boots_prompt import COLORS


BOOT_TYPES = ("大腿靴", "雨靴", "HUNTER雨靴", "透明靴", "骑士靴")

FOLLOW_OUTFIT = "跟着衣服搭配"

BREAST_SIZES = {
    "不指定": "",
    "平胸": "flat chest",
    "小胸": "small breasts",
    "中等": "medium breasts",
    "大胸": "large breasts",
    "巨乳": "huge breasts",
    "爆乳": "gigantic breasts",
}

class BootsGlovesPrompt:
    """靴子 + 手套提示词生成器:靴型 / 颜色 / 材质 / 外衬 / 手套 全部下拉选择。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "总开关": ("BOOLEAN", {
                    "default": True,
                    "label_on": "开",
                    "label_off": "关",
                    "tooltip": "总开关。关闭时靴子、合并两个文本输出返回空字符串，布尔输出为 False。",
                }),
                "靴子类型": (list(BOOT_TYPES), {
                    "default": "大腿靴",
                    "tooltip": "大腿靴 = 修身过膝靴；雨靴 = 高光模压橡胶过膝雨靴；HUNTER雨靴 = 及膝筒长、靴面带 HUNTER 品牌字；透明靴 = 透明 PVC 过膝靴；骑士靴 = 大腿靴筒长 + 骑士靴特征（现实马术/街头风的 riding boots，圆头 + 厚底，不是西幻盔甲骑士）。",
                }),
                "颜色": ([FOLLOW_OUTFIT] + list(COLORS), {
                    "default": FOLLOW_OUTFIT,
                    "tooltip": "下拉选择，带色块预览：黑色、白色排在最前；默认不写死颜色，生成 that match her outfit 跟着衣服配色。",
                }),
                "材质": (list(MATERIALS), {
                    "default": "无",
                    "tooltip": "材质词直接贴在靴子前面，并附带该材质独有的质感句：真皮 = waxed leather 柔光 + 细纹理；绒面 = soft brushed suede 哑光绒感 + 细绒纹理；玻璃 = transparent clear glass 透明玻璃 + 清脆折射；橡胶 = stiff thick one-piece molded rubber 硬质一体成型，无拉链无缝合，不带水珠；闪亮漆皮 = patent leather 镜面高光；亚光漆皮 = matte patent leather 柔雾低光泽 + 漆面质感（没有镜面强反光）；乳胶 = glossy latex 紧贴 + 亮面反光；PVC = transparent plastic PVC 透明塑胶靴方向（不追加额外句子）。无 = 不指定。底部「材质随机」打开时本项被忽略。",
                }),
                "外衬": (["无", "白色毛绒外衬"], {
                    "default": "无",
                    "tooltip": "选白色毛绒外衬会在句尾加上 featuring white fur cuffs。",
                }),
                "手套": (["有", "无"], {
                    "default": "有",
                    "tooltip": "是否附带手套提示词。选「无」时不输出任何手套句，具体写法由「手套模式」决定。",
                }),
                "手套模式": (["默认", "跟随材质"], {
                    "default": "默认",
                    "tooltip": "默认 = 固定输出你最初给的亮面乳胶手套原句，不跟靴子材质和颜色：wearing full-finger latex elbow gloves, glossy shiny latex with strong reflective highlights, extending past the elbows.；跟随材质 = 手套材质跟着靴子材质走（材质随机时跟着随机结果；靴子材质为「无」时兜底 thick opaque glossy latex），用加厚 full-finger + fully covering the hands 写法，颜色跟着靴子颜色走（靴子颜色默认跟着衣服搭配时写 matching）。",
                }),
                "材质随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "关闭",
                    "tooltip": "打开后每次调用从 真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC 里随机抽一个材质（不含「无」），上面的「材质」选项被忽略。",
                }),
                "胸部大小": (list(BREAST_SIZES), {
                    "default": "不指定",
                    "tooltip": "默认不指定，不输出任何胸部相关提示词；选择后会在「合并提示词」的靴子和手套之间追加对应英文描述。",
                }),
            },
        }

    RETURN_TYPES = ("STRING", "BOOLEAN", "STRING")
    RETURN_NAMES = ("靴子提示词", "总开关", "合并提示词")
    FUNCTION = "generate"
    CATEGORY = "text/prompt"
    SEARCH_ALIASES = ["boots gloves", "thigh-high boots", "rain boots", "clear boots", "riding boots", "靴子手套", "骑士靴"]
    DESCRIPTION = (
        "靴子 + 手套提示词生成器：可选颜色（默认跟着衣服配色）、材质（无 / 真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC，各自带独立纹理与光泽描述）、"
        "外衬（白色毛绒翻边）和靴型（大腿靴 / 雨靴 / HUNTER雨靴 / 透明靴 / 骑士靴），输出整句英文提示词；手套模式可选「默认」（固定输出原版亮面乳胶手套原句）或「跟随材质」（加厚手套并跟随靴子同材质，整只手包覆到过肘）。"
        "顶部有总开关（关闭时文本输出为空字符串、布尔输出为 False）；已移除独立的手套提示词输出（手套仍会合并进合并提示词）；"
        "带默认不输出的胸部大小选项（只在合并提示词中追加）。"
    )

    @classmethod
    def IS_CHANGED(cls, **kwargs):
        # 材质随机开着时强制每次队列重新执行,否则 ComfyUI 会缓存上次输出
        return float("nan") if kwargs.get("总开关", True) and kwargs.get("材质随机") else False

    def generate(self, 靴子类型, 颜色, 材质, 外衬, 手套, 材质随机=False, 手套模式="默认",
                 总开关=True, 胸部大小="不指定"):
        if not 总开关:
            return ("", False, "")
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
        elif 靴子类型 == "骑士靴":
            first = (
                f"all girl wearing sleek {color_prefix}{material_adj}thigh-high riding boots{match_tail} "
                f"with a round toe, a thick chunky sole and {finish}."
            )
            if material:
                material_part = f"piece of {material['noun']}"
            else:
                material_part = "material"
            second = (
                f"The boots are a single continuous {material_part} from thigh to toe, pull-on style, "
                f"fully enclosing the feet, with no visible fasteners{fur}. "
                "The shafts are thigh-high and reach the upper thighs, and the round toe and thick chunky sole "
                "give the boots the look of real-world casual riding boots."
            )
        else:  # 透明靴
            leading = "" if material and material["adjective"].startswith("transparent") else "transparent "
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

        boots = f"{first} {second}".rstrip(".") + ", no laces, no zippers"
        if 手套 == "无":
            glove_text = ""
        elif 手套模式 == "跟随材质":
            glove_text = glove_prompt(材质, color_word, matching=follows_outfit)
        else:
            glove_text = ORIGINAL_GLOVE_PROMPT
        combined = boots
        breast_text = BREAST_SIZES[胸部大小]
        if breast_text:
            combined += f", {breast_text}"
        if glove_text:
            combined += f". {glove_text[0].upper()}{glove_text[1:]}"
        return (boots, True, combined)


NODE_CLASS_MAPPINGS = {
    "BootsGlovesPrompt": BootsGlovesPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "BootsGlovesPrompt": "👢 靴子手套提示词生成器",
}
