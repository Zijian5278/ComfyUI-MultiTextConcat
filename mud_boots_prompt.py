# -*- coding: utf-8 -*-
"""
Mud Boots Prompt - 踩泥玩耍图提示词生成器

参考 ComfyUI-SlaaneshController 的随机/指定思路:
每一项既能固定成具体选项,也能交给 seed 随机挑,同一个 seed 永远生成同一段提示词。

固定骨架(按需求写死):
  - 女角色必须穿过膝长靴或过膝雨靴,两句基句二选一,颜色插在 thigh-high 前面
  - 靴子配置和句式参考 靴子手套提示词生成器:同一套材质库(真皮/绒面/玻璃/橡胶/闪亮漆皮/亚光漆皮/乳胶/PVC),
    材质词直接贴在靴子前面,并附带该材质独有的表面质感描述
  - 过膝雨靴带 HUNTER 品牌字和 wet-look sheen
  - 踩泥动作里再提一次 tall thigh-high boots,提高靴子占比
  - 人数 1~3 或随机,多人时按 first/second/third girl 分点描述
  - 可选加厚过肘手套:材质跟着每个人的靴子走(无材质时兜底厚亮面乳胶),thick opaque full-finger + 整只手包覆,不写指甲词
  - 场景以下雨 / 泥地为主,另有阳光沙滩和抽干水的脏泳池,踩泥动作单独一层
  - 皮肤只在正常肤色里挑,种族本身不带紫皮 / 绿皮
  - 种族、皮肤、衣服、背景、动作、构图都可以随机或指定
"""

import random

from .boot_materials import MATERIALS, ORIGINAL_GLOVE_PROMPT, RANDOM_MATERIALS, glove_prompt


# ============================================================
# 提示词素材
# ============================================================

# 踩泥节点坚持过膝靴型;材质用和 靴子手套提示词生成器 相同的 boot_materials.MATERIALS
BOOT_TYPES = ("过膝长靴", "过膝雨靴")

# 靴子 / 手套共用的色板:选项带色块和中文名,冒号后面才是写进提示词的英文
# 黑色、白色排最前,其余按色系排
COLORS = {
    "⬛ 黑色": "black",
    "⬜ 白色": "white",
    "⬛ 亮面黑": "glossy black",
    "⬛ 哑光黑": "matte black",
    "⬜ 象牙白": "ivory",
    "⬜ 奶油白": "cream",
    "🟥 猩红": "crimson red",
    "🟥 酒红": "wine red",
    "🟥 勃艮第红": "burgundy",
    "🟥 粉色": "pink",
    "🟥 玫红": "hot pink",
    "🟪 紫色": "purple",
    "🟪 薰衣草紫": "lavender",
    "🟦 藏青": "navy blue",
    "🟦 天蓝": "sky blue",
    "🟦 青绿": "teal",
    "🟩 森林绿": "forest green",
    "🟩 橄榄绿": "olive green",
    "🟫 棕色": "brown",
    "🟫 巧克力棕": "chocolate brown",
    "🟫 黄褐": "tan",
    "🟫 米色": "beige",
    "⬛ 灰色": "grey",
    "⬜ 银色": "silver",
    "🟨 金色": "gold",
    "🟨 黄色": "yellow",
    "🟧 橙色": "orange",
    "⬜ 透明": "translucent clear",
}

RACES = {
    "人类": "human woman",
    "欧洲人": "european woman",
    "亚洲人": "asian woman",
    "精灵": "elf woman, pointed ears, slender figure",
    "高等精灵": "high elf woman, long pointed ears, silver hair",
    "黑暗精灵": "dark elf woman, pointed ears, white hair",
    "半精灵": "half-elf woman, pointed ears",
    "恶魔娘": "demon girl, small horns, long thin tail",
    "魅魔": "succubus, curved horns, bat wings, long tail",
    "吸血鬼": "vampire woman, red eyes, sharp fangs",
    "猫娘": "catgirl, cat ears, fluffy tail",
    "狐娘": "fox girl, fox ears, fluffy tail",
    "狼娘": "wolf girl, wolf ears, bushy tail",
    "兔娘": "bunny girl, long rabbit ears",
    "龙娘": "dragon girl, curved horns, scaled tail",
    "提夫林": "tiefling woman, curved horns, pointed tail",
    "堕天使": "fallen angel, black feathered wings, broken halo",
    "妖精": "fairy, translucent wings, petite figure",
    "树妖": "dryad, vines and leaves in her hair",
    "九尾狐": "kitsune, nine fluffy tails, fox ears",
    "改造人": "cyborg woman, mechanical parts, glowing eyes",
}

# 只给正常人肤色,不再出现紫皮 / 绿皮
SKIN_TONES = {
    "白皙": "fair skin",
    "浅肤色": "light skin",
    "中等肤色": "medium skin",
    "小麦色": "tan skin",
    "橄榄色": "olive skin",
    "棕色": "brown skin",
    "深肤色": "dark skin",
}

CLOTHING = {
    "黑色乳胶紧身衣": "dressed in a tight black latex catsuit",
    "黑色皮衣": "dressed in a black leather bodysuit",
    "黄色雨衣": "dressed in a glossy yellow raincoat",
    "透明雨衣": "dressed in a translucent raincoat over lingerie",
    "大号卫衣短裤": "dressed in an oversized hoodie and denim shorts",
    "毛衣格子裙": "dressed in an oversized knit sweater and a pleated plaid skirt",
    "白衬衫黑裙": "dressed in a soaked white dress shirt and a black pencil skirt",
    "束腰纱裙": "dressed in a leather corset and a layered tulle skirt",
    "乳胶连体衣": "dressed in a high-cut latex leotard",
    "夏日连衣裙": "dressed in a light summer sundress",
    "比基尼短裤": "dressed in a bikini top and denim shorts",
    "斗篷紧身衣": "dressed in a hooded cloak over a black bodysuit",
    "水手服百褶裙": "dressed in a white sailor school uniform with a pleated skirt",
    "水兵月魔法少女服": "dressed in a sailor moon style magical girl outfit, white sailor dress with a navy sailor collar, red bow and heart brooch, layered pleated skirt in white, yellow, red and blue, large pink bow at the back",
    "魔法少女服": "dressed in a colorful magical girl outfit with a frilly layered skirt, puff sleeves, ribbon bows and a star-shaped brooch",
    "女仆服": "dressed in a pale pink and white maid outfit with ruffled trim, puffy sleeves, bows, a fitted bodice, a short layered skirt and a frilled headpiece",
    "魅魔礼服": "dressed in a glossy black latex succubus dress with a corset-like top, crisscross lacing, gold buckles, garter straps and a large vivid pink bow at the neck, bat wings extending from her back",
    "高开叉修女服": "dressed in a black nun habit with a high side slit, white coif and veil",
    "高开叉旗袍": "dressed in a china dress with high side slits",
    "乳胶护士服": "dressed in a glossy white latex nurse bodysuit with black trim, high collar and corset-like waist, white nurse cap",
    "体育课服": "dressed in a gym uniform, white short-sleeve athletic shirt with a navy V-neck collar and sleeve trim, navy gym shorts with white side stripes",
    "日式体育服": "dressed in a japanese gym uniform, white short-sleeve t-shirt and blue buruma shorts",
    "军装连衣裙": "dressed in a white military dress uniform with gold buttons, epaulettes, braided cords, star insignia and rainbow-striped collar accents",
    "长风衣高领": "dressed in a long coat and a sleeveless turtleneck",
}

BACKGROUNDS = {
    "雨后泥泞土路": "standing in a deep muddy puddle on a rain-soaked dirt road, heavy rain, overcast grey sky",
    "雨后森林小径": "wading through a muddy forest trail after heavy rain, wet leaves, shallow puddles reflecting the grey light, drizzle",
    "水稻田": "standing in a flooded rice paddy, ankle-deep mud between rows of seedlings, steady rain",
    "雨中工地": "in an abandoned construction site in the rain, churned mud, deep puddles, raindrops on the camera lens",
    "雨夜小巷": "in a narrow city back alley at night, muddy puddles, neon reflections on wet asphalt, rain pouring down",
    "雨中农场": "in a muddy farmyard in the rain, wet straw, deep puddles, a wooden barn in the background",
    "沼泽栈道": "on a flooded swamp boardwalk after a storm, tall reeds, dark water and mud, fine drizzle",
    "花园泥地": "in a garden lawn turned to mud after a thunderstorm, wet flower beds, rain splashing",
    "麦田泥路": "on a muddy path through a wheat field during a summer rain shower, wet stalks, dark clouds",
    "淹没的采石场": "at the edge of a flooded quarry, deep mud and standing water, rain falling on the surface",
    "雨天停车场": "in an empty parking lot at night, mud puddles under the streetlights, rain and mist",
    "雨中战壕": "in a rain-soaked battlefield trench, churned mud, puddles, fog and drizzle",
    "漏雨的温室": "inside a leaking greenhouse, rainwater dripping onto muddy ground, fogged glass, puddles",
    "雨中海滩": "on a rainy beach, wet dark sand and muddy tidal pools, rain and wind blowing her hair",
    "泥地越野赛道": "on a muddy motocross track in the rain, ruts filled with brown water, mud splattered everywhere",
    "雨后公园": "in a park turned muddy after a storm, soaked grass, fallen branches, light rain",
    "阳光沙滩": "on a sunny sandy beach with wet sand and shallow muddy tide pools, bright sunlight, gentle waves, clear blue sky",
    "抽干的脏泳池": "in a drained dirty swimming pool, cracked tiles, muddy puddles and stains on the empty pool floor, debris left behind",
    "雨后学校操场": "in a schoolyard after the rain, wet running track and muddy puddles, chain-link fence and school building in the background, light drizzle",
}

ACTIONS = {
    "踩水坑": "stomping down into a muddy puddle, muddy water splashing over her tall thigh-high boots",
    "深泥里跋涉": "wading slowly through deep mud, her tall thigh-high boots sinking into the soft ground",
    "踢起泥水": "kicking muddy water with her tall thigh-high boots, dark splashes flying through the air",
    "迎面走来": "walking toward the camera through the mud, mud splattered across her tall thigh-high boots",
    "站定看靴": "standing straight with her legs together, looking down at her mud-splattered tall thigh-high boots",
    "单腿前伸": "extending one leg straight forward to show off her tall thigh-high boots, muddy water dripping from the heel",
    "踮脚站泥": "standing on tiptoe in the wet mud with both knees straight, her tall thigh-high boots fully visible",
    "转身甩泥": "spinning in place with her skirt flaring out, her tall thigh-high boots sending mud flying",
    "叉腿站稳": "standing with her legs wide apart and planted firmly in the mud, her tall thigh-high boots gleaming",
}

SHOTS = {
    "全身": "full body",
    "七分身": "cowboy shot",
    "仰拍全身": "from a low angle, full body",
    "背影全身": "full body from behind",
}

# 下拉框里的特殊项,全中文显示,靠全等判断
RANDOM = "🎲 随机"
CUSTOM = "自定义"
MATCH_BOOTS = "与靴子同色"

# 多人时按顺序点名,最多三人
GIRL_LABELS = ("the first girl", "the second girl", "the third girl")


def _combo(options, default, tooltip):
    return (options, {"default": default, "tooltip": tooltip})


def _pick(rng, choice, table):
    """按选项取值:随机交给 seed,其余直接查表。"""
    if choice == RANDOM:
        return table[rng.choice(list(table))]
    return table[choice]


def _pick_key(rng, choice, table):
    """只挑键,不取值。靴子基句还要再套颜色。"""
    if choice == RANDOM:
        return rng.choice(list(table))
    return choice


def _pick_or_custom(rng, choice, custom, table, fallback=""):
    if choice == CUSTOM:
        return custom.strip() or fallback
    return _pick(rng, choice, table)


def _resolve_color(rng, choice, custom):
    """返回固定颜色;选随机则返回 None,交给调用方逐个随机。"""
    if choice == RANDOM:
        return None
    if choice == CUSTOM:
        return custom.strip()
    return COLORS[choice]


def _build_boot_line(boot_type, color_text, material_name, fur):
    """按 靴子手套提示词生成器 的材质写法,拼出踩泥节点的过膝靴整句。"""
    material = MATERIALS[material_name]
    color_prefix = f"{color_text} " if color_text else ""
    material_adj = f"{material['adjective']} " if material else ""
    finish = material["finish"] if material else "a smooth, uninterrupted surface"

    if boot_type == "过膝长靴":
        first = f"wearing sleek {color_prefix}{material_adj}thigh-high boots with {finish}."
        if material:
            material_part = f"piece of {material['noun']}"
        else:
            material_part = "material"
        second = (
            f"The boots are a single continuous {material_part} from thigh to toe, pull-on style, "
            f"fully enclosing the feet, with no visible fasteners{fur}."
        )
    else:  # 过膝雨靴
        first = f"wearing sleek {color_prefix}{material_adj}thigh-high rain boots with {finish}."
        material_noun = material["noun"] if material else "glossy molded rubber"
        second = (
            f"The boots are a single continuous piece of {material_noun} from thigh to toe, "
            f"pull-on style, fully enclosing the feet, with no visible fasteners{fur}. "
            'The visible brand text "HUNTER" appears on the boot fronts. '
            "The seamless shaft has a wet-look sheen."
        )
    if material and material["detail"]:
        second += f" {material['detail']}"
    return f"{first} {second}"


class MudBootsPrompt:
    """踩泥玩耍图提示词:过膝长靴 / 过膝雨靴,下雨泥地,随机或指定角色。"""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "靴子类型": _combo(
                    [RANDOM] + list(BOOT_TYPES), RANDOM,
                    "过膝长靴 / 过膝雨靴（雨靴带 HUNTER 品牌字和 wet-look sheen）。随机则每个 seed 换一种。",
                ),
                "靴子颜色": _combo(
                    [RANDOM] + list(COLORS) + [CUSTOM], RANDOM,
                    "随机、指定具体颜色，或选自定义后填「自定义靴子颜色」。",
                ),
                "靴子材质": _combo(
                    [RANDOM, "无"] + list(RANDOM_MATERIALS), RANDOM,
                    "和靴子手套生成器同一套材质：真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC。随机时从这 8 种里抽，不含「无」；多人时每人各自随机。材质写法会带独有的光泽和纹理描述。",
                ),
                "靴子外衬": _combo(
                    ["无", "白色毛绒外衬"], "无",
                    "选白色毛绒外衬会在靴子句尾加上 featuring white fur cuffs。",
                ),
                "手套": _combo(
                    [RANDOM, "戴", "不戴"], "戴",
                    "是否戴过肘手套。具体写法由「手套模式」决定。默认戴。",
                ),
                "手套模式": _combo(
                    ["默认", "跟随材质"], "默认",
                    "默认 = 固定输出你最初给的亮面乳胶手套原句，不带颜色、不跟材质：wearing full-finger latex elbow gloves, glossy shiny latex with strong reflective highlights, extending past the elbows.；跟随材质 = 手套材质跟着每个人的靴子走（靴子材质为「无」时兜底 thick opaque glossy latex），用加厚 full-finger + fully covering the hands 写法，手套颜色由「手套颜色」控制。",
                ),
                "手套颜色": _combo(
                    [MATCH_BOOTS, RANDOM] + list(COLORS) + [CUSTOM], MATCH_BOOTS,
                    "只在手套模式为「跟随材质」时生效；默认跟靴子同色，也可以随机、指定或自定义。",
                ),
                "人数": _combo(
                    [RANDOM, "1 人", "2 人", "3 人"], "1 人",
                    "1~3 人，或随机。多人时每人各自随机种族、靴色、手套、姿态。",
                ),
                "种族": _combo(
                    [RANDOM] + list(RACES) + [CUSTOM], RANDOM,
                    "精灵、恶魔、猫娘……随机或指定。多人时随机会给每人抽不同的。自定义时填「自定义种族」。",
                ),
                "肤色": _combo(
                    [RANDOM] + list(SKIN_TONES) + [CUSTOM], "白皙",
                    "只在正常肤色里挑，不会出紫皮 / 绿皮。默认白皙。自定义时填「自定义肤色」。",
                ),
                "衣服": _combo(
                    [RANDOM] + list(CLOTHING) + [CUSTOM], RANDOM,
                    "乳胶衣、雨衣、水手服、女仆服……随机或指定。自定义时填「自定义衣服」。",
                ),
                "多人服装": _combo(
                    ["统一服装", "各自随机"], "统一服装",
                    "多人时只统一「衣服」这一项：其余靴子颜色、手套、姿态照旧各自随机。单人不生效。",
                ),
                "背景": _combo(
                    [RANDOM] + list(BACKGROUNDS) + [CUSTOM], RANDOM,
                    "下雨 / 泥地为主，外加阳光沙滩、抽干水的脏泳池、雨后学校操场。自定义时填「自定义背景」。",
                ),
                "动作": _combo(
                    [RANDOM] + list(ACTIONS), RANDOM,
                    "全部是直腿站姿，膝盖不弯、不遮挡靴筒；随机或指定。",
                ),
                "构图": _combo(
                    [RANDOM] + list(SHOTS), "全身",
                    "默认全身，保证过膝靴完整入镜。",
                ),
                "前缀": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "放在最前面的自定义提示词，例如画风 / 质量词：masterpiece, best quality。",
                }),
                "后缀": ("STRING", {
                    "default": "",
                    "multiline": True,
                    "tooltip": "追加在最后的自定义提示词，例如镜头 / 画质：photorealistic, 50mm, shallow depth of field。",
                }),
                "种子": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 0xffffffffffffffff,
                    "control_after_generate": True,
                    "tooltip": "随机种子：同一个 seed 生成同一套组合，换 seed 换一套。",
                }),
                "使用成品动漫角色": _combo(
                    ["否", "是"], "否",
                    "选「是」时不生成种族 / 肤色 / 衣服，靴子和手套也不带颜色——适合先在别处固定好角色，这里只补装备。",
                ),
            },
            "optional": {
                "自定义靴子颜色": ("STRING", {"default": "", "tooltip": "「靴子颜色」选自定义时使用，例如 \"dark red\""}),
                "自定义手套颜色": ("STRING", {"default": "", "tooltip": "「手套颜色」选自定义时使用，例如 \"black\""}),
                "自定义种族": ("STRING", {"default": "", "tooltip": "「种族」选自定义时使用，例如 \"elf woman, pointed ears\""}),
                "自定义肤色": ("STRING", {"default": "", "tooltip": "「肤色」选自定义时使用，例如 \"pale skin\""}),
                "自定义衣服": ("STRING", {"default": "", "tooltip": "「衣服」选自定义时使用，例如 \"dressed in a wet black dress\""}),
                "自定义背景": ("STRING", {"default": "", "tooltip": "「背景」选自定义时使用，例如 \"in a muddy alley, heavy rain\""}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("提示词",)
    FUNCTION = "generate"
    CATEGORY = "text/prompt"
    SEARCH_ALIASES = ["mud boots", "thigh-high boots", "rain boots", "踩泥", "过膝靴"]
    DESCRIPTION = (
        "踩泥玩耍图提示词生成器：女角色穿 sleek 过膝长靴或带 HUNTER 标签的过膝雨靴，"
        "靴子材质与靴子手套提示词生成器共用（无 / 真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC，可随机或指定），并支持白色毛绒外衬。"
        "支持 1~3 人或随机，多人可统一服装或各自随机；颜色、手套、种族、皮肤、衣服、背景、动作、构图都可随机或指定。"
        "手套有两种模式：默认 = 固定输出原版亮面乳胶手套原句（不带颜色）；跟随材质 = 手套颜色 + 加厚过肘款，材质跟着对应角色的靴子材质走（靴子无材质时兜底厚亮面乳胶），用 thick / opaque / full-finger / fully covering the hands 强调厚度和整手包覆。"
        "选「使用成品动漫角色」时不生成种族 / 肤色 / 衣服，靴子和手套也不带颜色，只留装备和场景。"
        "皮肤只出正常肤色，背景以下雨 / 泥地为主，另有阳光沙滩、抽干水的脏泳池和雨后学校操场，同一 seed 组合可复现。"
    )

    def generate(self, 靴子类型, 靴子颜色, 靴子材质, 靴子外衬, 手套, 手套颜色, 人数, 种族, 肤色, 衣服, 多人服装,
                 背景, 动作, 构图, 前缀, 后缀, 种子, 使用成品动漫角色,
                 自定义靴子颜色="", 自定义手套颜色="", 自定义种族="", 自定义肤色="",
                 自定义衣服="", 自定义背景="", 手套模式="默认"):
        boot_type, boot_color, gloves, glove_color = 靴子类型, 靴子颜色, 手套, 手套颜色
        boot_material, boot_lining = 靴子材质, 靴子外衬
        glove_mode = 手套模式
        girls, race, skin, clothing, multi_clothing = 人数, 种族, 肤色, 衣服, 多人服装
        background, action, shot = 背景, 动作, 构图
        prefix, suffix, seed = 前缀, 后缀, 种子
        custom_boot_color, custom_glove_color = 自定义靴子颜色, 自定义手套颜色
        custom_race, custom_skin = 自定义种族, 自定义肤色
        custom_clothing, custom_background = 自定义衣服, 自定义背景
        ready_made = 使用成品动漫角色 == "是"

        rng = random.Random(seed)

        # ---- 固定项:选了具体的就全队共用,选随机就每人各抽 ----
        count = rng.randint(1, 3) if girls == RANDOM else int(girls[0])
        boot_type_name = _pick_key(rng, boot_type, BOOT_TYPES)
        boot_color_fixed = _resolve_color(rng, boot_color, custom_boot_color)
        fur = ", featuring white fur cuffs" if boot_lining == "白色毛绒外衬" else ""
        gloves_fixed = None if gloves == RANDOM else gloves == "戴"
        if glove_color == MATCH_BOOTS:
            glove_color_fixed = MATCH_BOOTS
        else:
            glove_color_fixed = _resolve_color(rng, glove_color, custom_glove_color)

        # ---- 多人时只统一衣服,其余全按人随机 ----
        shared_clothing = None
        if count > 1 and multi_clothing == "统一服装":
            shared_clothing = _pick_or_custom(rng, clothing, custom_clothing, CLOTHING)

        people = []
        for _ in range(count):
            if ready_made:
                race_text = skin_text = clothing_text = ""
            else:
                race_text = _pick_or_custom(rng, race, custom_race, RACES, fallback="woman")
                skin_text = _pick_or_custom(rng, skin, custom_skin, SKIN_TONES, fallback="fair skin")
                clothing_text = shared_clothing
                if clothing_text is None:
                    clothing_text = _pick_or_custom(rng, clothing, custom_clothing, CLOTHING)
            boot_color_text = boot_color_fixed
            if ready_made:
                boot_color_text = ""
            elif boot_color_text is None:
                boot_color_text = rng.choice(list(COLORS.values()))
            material_name = boot_material
            if material_name == RANDOM:
                material_name = rng.choice(RANDOM_MATERIALS)
            wear_gloves = gloves_fixed if gloves_fixed is not None else rng.random() < 0.6
            glove_line = ""
            if wear_gloves:
                if glove_mode == "跟随材质":
                    if ready_made:
                        glove_color_text = ""
                    elif glove_color_fixed == MATCH_BOOTS:  # 跟自己的靴子同色
                        glove_color_text = boot_color_text
                    elif glove_color_fixed is None:
                        glove_color_text = rng.choice(list(COLORS.values()))
                    else:
                        glove_color_text = glove_color_fixed
                    glove_line = glove_prompt(material_name, glove_color_text, matching=not glove_color_text)
                else:
                    glove_line = ORIGINAL_GLOVE_PROMPT
            action_text = _pick(rng, action, ACTIONS)
            boot_line = _build_boot_line(boot_type_name, boot_color_text, material_name, fur)
            people.append((race_text, skin_text, clothing_text, boot_line, glove_line, action_text))

        shot_text = _pick(rng, shot, SHOTS)
        background_text = _pick_or_custom(rng, background, custom_background, BACKGROUNDS)
        if count > 1:
            background_text = background_text.replace(" her ", " their ")

        lines = []
        if prefix.strip():
            lines.append(prefix.strip())

        if count == 1:
            race_text, skin_text, clothing_text, boot_line, glove_line, action_text = people[0]
            char_line = f"{shot_text}, 1girl, solo"
            if race_text:
                char_line += f", adult {race_text}, {skin_text}"
            if clothing_text:
                char_line += f", {clothing_text}"
            lines.append(char_line)
            lines.append(boot_line)
            if glove_line:
                lines.append(glove_line)
            lines.append(action_text)
        else:
            lines.append(f"{shot_text}, {count}girls")
            for label, (race_text, skin_text, clothing_text, boot_line, glove_line, action_text) in zip(GIRL_LABELS, people):
                sentences = []
                if race_text:
                    head = [f"adult {race_text}", skin_text]
                    if clothing_text:
                        head.append(clothing_text)
                    sentences.append(", ".join(head) + ".")
                for text in (boot_line, glove_line, action_text):
                    if text:
                        sentences.append(text[0].upper() + text[1:])
                lines.append(f"{label}: " + " ".join(sentences))

        if background_text:
            lines.append(background_text)
        if suffix.strip():
            lines.append(suffix.strip())

        return ("\n".join(lines),)


NODE_CLASS_MAPPINGS = {
    "MudBootsPrompt": MudBootsPrompt,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MudBootsPrompt": "👢 踩泥玩耍提示词 (过膝靴/雨靴)",
}
