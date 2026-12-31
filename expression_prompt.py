# -*- coding: utf-8 -*-
"""
Character Expression Prompt - 角色表情提示词补充 (3 女 + 1 男)

保留用户给定的表情提示词，中文下拉选择、英文原样输出。
不带左右侧、性别站位或中文翻译；后续新增表情只需往 EXPRESSIONS 里加条目。
"""

import random


NONE = "不指定"

BLUSH_GROUP = (
    "羞耻/潮红/失神",
    "羞耻/潮红/失神（跳蛋版）",
    "羞耻/潮红/失神（假肉棒版）",
)

# 中文选项 -> 英文表情提示词（原样输出，不加左右侧描述和其他前后缀）
# 潮红组固定放在末尾，以后新增其他表情请加在潮红组前面；随机时潮红组权重为其他表情的 1/3。
EXPRESSIONS = {
    "高冷/漠视/阴沉": (
        "cold expression, deadpan, emotionless, disdainful look, looking down at viewer, "
        "shadow over eyes, glowing blue eyes, expressionless face, indifferent, aloof, "
        "slightly parted lips, intimidating gaze"
    ),
    "狂气/病娇/愉悦": (
        "manic grin, crazy smile, yandere expression, glowing red eyes, "
        "sadistic pleasure, malicious smirk, looking at viewer, "
        "eye shadow, ecstatic, unhinged"
    ),
    "高傲/鄙夷/厌恶": (
        "haughty expression, arrogant, contemptuous, disgusted look, looking down at viewer, "
        "chin raised, shadow over eyes, narrowed eyes, furrowed brow, wrinkled nose, "
        "upper lip curled in disgust, deep frown, downturned mouth, corners of mouth pulled down, "
        "mouth twisted into a grimace, gritted teeth in disgust, scowl, aloof"
    ),
    "魅魔姐姐/邪恶魅惑/爱心眼": (
        "mature woman, older sister type, wicked seductive smile, evil alluring grin, "
        "heart-shaped pupils, pink hearts in eyes, glowing pink eyes, half-lidded eyes, "
        "looking at viewer, flushed cheeks, rosy blush, teasing expression, seductive gaze"
    ),
    "鼓脸/微怒/埋怨": (
        "puffed cheeks, pouting lips, small frown, slightly furrowed brows, "
        "mildly angry expression, sulky pout, grudging resentful look, half-lidded eyes, "
        "downward glance, light blush, grumpy face"
    ),
    "开怀大笑": (
        "hearty laugh, open-mouth laugh, wide toothy smile, wide open eyes, bright sparkling eyes, "
        "raised cheeks, raised eyebrows, joyful expression, looking at viewer, lively, cheerful"
    ),
    "泪眼/委屈/无措": (
        "wide open eyes, teary eyes, eyes welling with tears, glistening tears, "
        "concentric ringed pupils, raised inner eyebrows, furrowed brows, "
        "heavy blush, full-face blush, rosy cheeks, sweatdrops, sweat beading on her face, "
        "small wavy mouth, trembling lips, downturned mouth corners, flustered expression, "
        "distressed look, shocked and overwhelmed, staring at viewer"
    ),
    "泪眼/惊惶/颤抖": (
        "wide open eyes, teary eyes, eyes welling with tears, glistening tears, "
        "prominent spiral eyes, hypnotic swirling spiral pupils, bold thick spiral pattern "
        "across both irises, dizzy spiral gaze, raised inner eyebrows, furrowed brows, "
        "heavy blush, full-face blush, rosy cheeks, sweatdrops, sweat beading on her face, "
        "small wavy mouth, trembling lips, downturned mouth corners, flustered expression, "
        "distressed look, shocked and overwhelmed, staring at viewer"
    ),
    "冷眼/无语/呆滞": (
        "jitome, flat upper eyelids, listless eyes, apathetic look, half-closed eyes, "
        "half-lidded eyes, dead eyes, bored, unimpressed, blank stare, flat expression, "
        "open mouth, small open mouth, oval mouth, slightly parted lips, relaxed eyebrows, "
        "light blush, looking at viewer"
    ),
    "狂赌之渊/病娇狂气/潮红愉悦": (
        "glowing red eyes, red eye glow, yandere expression, manic grin, wide open eyes, "
        "crazy smile, unhinged, heavy blush, flushed face, ecstatic expression, "
        "euphoric pleasure, sadistic delight, open-mouth laugh, intense gaze, looking at viewer, "
        "glossy lips"
    ),
    "羞耻/潮红/失神": (
        "heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, "
        "half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, "
        "saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute"
    ),
    "羞耻/潮红/失神（跳蛋版）": (
        "heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, "
        "half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, "
        "saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute, "
        "small wireless remote control held in her hand with her finger pressing the button, "
        "intense vibration effect around her hips, strong visible vibration waves and "
        "trembling lines around her lower body, love juice flowing down her thighs, "
        "glistening clear liquid trailing down her inner thighs"
    ),
    "羞耻/潮红/失神（假肉棒版）": (
        "heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, "
        "half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, "
        "saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute, "
        "deep internal pressure pushing upward inside her, clearly visible rounded bulge just below "
        "her navel under the dress, dress stretched taut over the rounded bulge, soft fabric folds "
        "radiating around the bulge, strong rhythmic vibration waves under the fabric, visible motion "
        "lines around her lower belly, quivering lower abdomen, "
        "love juice flowing down her thighs, glistening clear liquid trailing down her inner thighs"
    ),
}


class ExpressionPromptSupplement:
    """最多 3 名女角色 + 1 名男角色的中文下拉表情提示词补充节点。"""

    @classmethod
    def INPUT_TYPES(cls):
        options = [NONE] + list(EXPRESSIONS)
        return {
            "required": {
                "总开关": ("BOOLEAN", {
                    "default": True,
                    "label_on": "开",
                    "label_off": "关",
                    "tooltip": "总开关。关闭时直接输出空字符串，忽略所有表情选择和随机开关。",
                }),
                "女1表情": (options, {
                    "default": NONE,
                    "tooltip": "第一位女角色的表情；选「不指定」则这一位不输出。",
                }),
                "女1随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "固定",
                    "tooltip": "打开后每次队列从当前表情库里随机抽一个，忽略左边的「女1表情」；关闭则使用左边选中的表情。",
                }),
                "女2表情": (options, {
                    "default": NONE,
                    "tooltip": "第二位女角色的表情；不指定则跳过。",
                }),
                "女2随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "固定",
                    "tooltip": "打开后每次队列从当前表情库里随机抽一个，忽略左边的「女2表情」；关闭则使用左边选中的表情。",
                }),
                "女3表情": (options, {
                    "default": NONE,
                    "tooltip": "第三位女角色的表情；不指定则跳过。",
                }),
                "女3随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "固定",
                    "tooltip": "打开后每次队列从当前表情库里随机抽一个，忽略左边的「女3表情」；关闭则使用左边选中的表情。",
                }),
                "男1表情": (options, {
                    "default": NONE,
                    "tooltip": "男角色的表情；不指定则跳过。",
                }),
                "男1随机": ("BOOLEAN", {
                    "default": False,
                    "label_on": "随机",
                    "label_off": "固定",
                    "tooltip": "打开后每次队列从当前表情库里随机抽一个，忽略左边的「男1表情」；关闭则使用左边选中的表情。",
                }),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("表情提示词",)
    FUNCTION = "generate"
    CATEGORY = "text/prompt"
    SEARCH_ALIASES = ["expression", "facial expression", "emotion", "表情", "表情提示词", "角色表情"]
    DESCRIPTION = (
        "角色表情提示词补充节点：最多 3 名女角色 + 1 名男角色，每个角色从中文下拉选择表情，"
        "输出对应的英文原句。当前保留十三组表情提示词；潮红组固定在列表末尾，随机权重为其他表情的 1/3；支持总开关和每个槽独立的随机开关。"
    )

    @classmethod
    def IS_CHANGED(cls, 总开关=True, 女1随机=False, 女2随机=False, 女3随机=False, 男1随机=False, **kwargs):
        # 总开关打开且任意随机开关启用时，强制 ComfyUI 每次队列重新执行，避免缓存随机结果
        if 总开关 and any((女1随机, 女2随机, 女3随机, 男1随机)):
            return float("nan")
        return False

    def generate(self, 总开关=True, 女1表情=NONE, 女1随机=False, 女2表情=NONE, 女2随机=False,
                 女3表情=NONE, 女3随机=False, 男1表情=NONE, 男1随机=False):
        if not 总开关:
            return ("",)
        slots = (
            ("The first girl", 女1表情, 女1随机),
            ("The second girl", 女2表情, 女2随机),
            ("The third girl", 女3表情, 女3随机),
            ("The man", 男1表情, 男1随机),
        )
        lines = []
        for subject, choice, randomize in slots:
            if randomize:
                keys = tuple(EXPRESSIONS)
                weights = tuple(1/3 if key in BLUSH_GROUP else 1 for key in keys)
                choice = random.choices(keys, weights=weights, k=1)[0]
            if choice == NONE:
                continue
            lines.append(f"{subject}: {EXPRESSIONS[choice]}")
        return ("\n".join(lines),)


NODE_CLASS_MAPPINGS = {
    "ExpressionPromptSupplement": ExpressionPromptSupplement,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ExpressionPromptSupplement": "😊 角色表情提示词补充 (3女1男)",
}
