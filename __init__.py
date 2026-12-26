# -*- coding: utf-8 -*-
"""
multi_text_concat
=================
多文本可切换拼接 + 图片混淆/解混淆 (Gilbert 2D) + 踩泥玩耍提示词 + 靴子手套提示词 + 角色表情提示词补充

模块列表:
  - .multi_text_concat   : 文本拼接 (原始插件)
  - .image_obfuscate     : 基于 Hilbert/Gilbert 2D 曲线的图片混淆 (新增)
  - .mud_boots_prompt    : 踩泥玩耍图提示词,过膝长靴/雨靴 (新增)
  - .boots_gloves_prompt : 靴子手套提示词生成器,大腿靴/雨靴/透明靴 (新增)
  - .expression_prompt    : 角色表情提示词补充,3 女 + 1 男 (新增)

各自解耦,按需加载。任何一个出问题不会拖垮另一个。
"""

# 文本拼接
from .multi_text_concat import (
    NODE_CLASS_MAPPINGS as TEXT_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as TEXT_NODE_DISPLAY_NAME_MAPPINGS,
)

# 图片混淆/解混淆
from .image_obfuscate import (
    NODE_CLASS_MAPPINGS as IMAGE_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as IMAGE_NODE_DISPLAY_NAME_MAPPINGS,
)

# 踩泥玩耍提示词
from .mud_boots_prompt import (
    NODE_CLASS_MAPPINGS as MUD_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as MUD_NODE_DISPLAY_NAME_MAPPINGS,
)

# 靴子手套提示词生成器
from .boots_gloves_prompt import (
    NODE_CLASS_MAPPINGS as BOOTS_GLOVES_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as BOOTS_GLOVES_DISPLAY_NAME_MAPPINGS,
)

# 角色表情提示词补充
from .expression_prompt import (
    NODE_CLASS_MAPPINGS as EXPRESSION_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as EXPRESSION_DISPLAY_NAME_MAPPINGS,
)


NODE_CLASS_MAPPINGS = {}
NODE_CLASS_MAPPINGS.update(TEXT_NODE_CLASS_MAPPINGS)
NODE_CLASS_MAPPINGS.update(IMAGE_NODE_CLASS_MAPPINGS)
NODE_CLASS_MAPPINGS.update(MUD_NODE_CLASS_MAPPINGS)
NODE_CLASS_MAPPINGS.update(BOOTS_GLOVES_CLASS_MAPPINGS)
NODE_CLASS_MAPPINGS.update(EXPRESSION_CLASS_MAPPINGS)

NODE_DISPLAY_NAME_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS.update(TEXT_NODE_DISPLAY_NAME_MAPPINGS)
NODE_DISPLAY_NAME_MAPPINGS.update(IMAGE_NODE_DISPLAY_NAME_MAPPINGS)
NODE_DISPLAY_NAME_MAPPINGS.update(MUD_NODE_DISPLAY_NAME_MAPPINGS)
NODE_DISPLAY_NAME_MAPPINGS.update(BOOTS_GLOVES_DISPLAY_NAME_MAPPINGS)
NODE_DISPLAY_NAME_MAPPINGS.update(EXPRESSION_DISPLAY_NAME_MAPPINGS)


__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
