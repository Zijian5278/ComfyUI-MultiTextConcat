# Multi Text Concat (可切换文本拼接)

ComfyUI 自定义节点 —— 提供多个文本输入槽，每个槽可独立开关，拼接所有启用的文本。

> GitHub 仓库：<https://github.com/zijian5278/ComfyUI-MultiTextConcat>
>
> 本仓库是一个合集包，包含：
> `Multi Text Concat`（文本拼接）、`Gilbert 图片混淆`（保存 / 预览）、`👢 踩泥玩耍提示词 (过膝靴/雨靴)`、`👢 靴子手套提示词生成器`、`😊 角色表情提示词补充 (3女1男)`。
> 全部为本地纯 Python 节点，不联网、不下载模型，不需要额外 pip 依赖（图片混淆用 ComfyUI 自带的 numpy / torch / Pillow）。

## 重装系统后重新安装

在 ComfyUI 根目录打开终端：

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/zijian5278/ComfyUI-MultiTextConcat.git multi_text_concat
```

也可以直接下载仓库 ZIP，解压后把文件夹改名为 `multi_text_concat` 放进 `ComfyUI/custom_nodes/`。重启 ComfyUI 即生效，节点位置：

- `text/utils` → Multi Text Concat (可切换文本拼接)
- `text/prompt` → 👢 踩泥玩耍提示词 (过膝靴/雨靴)、👢 靴子手套提示词生成器、😊 角色表情提示词补充 (3女1男)
- `image/obfuscate` → 🌀 图片混淆 / 混淆并保存 / 混淆并预览 (Gilbert 2D)

## 工作流备份

- [图生提示词生图MOSS.json](workflows/图生提示词生图MOSS.json)（2026-12-26 从本机 `ComfyUI/user/default/workflows/` 备份；110 节点 / 136 连线）

## 功能

- **8 个文本槽**（可在源码 `NUM_SLOTS` 常量修改）
- 每个槽：**多行文本** + **启用开关**（默认关闭）
- **自定义拼接符号**：默认 `\n`（换行符），支持所有 unicode 转义：
  - `\n` → 换行符
  - `\t` → 制表符
  - `\\` → 反斜杠
  - `\,` → 字面逗号
  - 留空 = 默认换行
- 输出类型：`STRING`，可连接到任何文本输入节点

## 安装

把整个 `multi_text_concat` 文件夹复制到：

```
ComfyUI/custom_nodes/
```

重启 ComfyUI。在节点菜单的 **text/utils** 分类下找到：

> **Multi Text Concat (可切换文本拼接)**

## 使用示例

### 场景 1：合并多个 LLM 提示词
- text_1: `请用一句话概括这张图片` ✓ enabled
- text_2: `请列出图中的主要物体` ✓ enabled
- text_3: `请翻译成英文` ☐ disabled
- separator: `\n\n`
- 输出：`请用一句话概括这张图片\n\n请列出图中的主要物体`

### 场景 2：CSV 风格拼接
- text_1: `name` ✓ enabled
- text_2: `age` ✓ enabled
- text_3: `city` ✓ enabled
- separator: `,`
- 输出：`name,age,city`

### 场景 3：制表符分隔
- text_1: `列1` ✓ enabled
- text_2: `列2` ✓ enabled
- separator: `\t`
- 输出：`列1\t列2`

## 注意事项

- **空文本自动跳过**：即使开关打开，留空的文本也不会参与拼接
- **顺序固定**：按 text_1 → text_8 顺序拼接，不可乱序
- **开关默认全关**：需要手动勾选要启用的槽

## 调整槽数量

打开 `multi_text_concat.py`，修改：

```python
NUM_SLOTS = 8  # 改成 16 就是 16 槽，以此类推
```

重启 ComfyUI 即可。

---

# 🌀 图片混淆 (Gilbert 2D)

ComfyUI 自定义节点 —— 基于 **Gilbert 2D 空间填充曲线** 的图片混淆/解混淆
（与 https://xfqtphx.netlify.app/ "小番茄图片混淆" 算法一致）。

混淆后的图片即使被 JPEG 重压缩仍能保持色彩和主要结构。

## 节点

**节点菜单 → image/obfuscate → 🌀 图片混淆 (Gilbert 2D)**

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `image` | IMAGE | (必填) | 待处理的图片 BHWC float32 张量 |
| `mode` | COMBO | `obfuscate` | `obfuscate` = 混淆、`deobfuscate` = 解混淆 |
| `offset_factor` | FLOAT (0–1) | `0.6180…` ⬅ 黄金比例 | 沿曲线位移占像素总数的比例。默认与原页一致。<br>**混淆与解混淆必须使用同一个 offset_factor 才能还原** |
| `verbose` | BOOLEAN | False | 控制台打印耗时与位移量 |

输出：与输入同 shape 的 `IMAGE` 张量。

## 算法原理

1. 在 W×H 矩形上递归生成 **Gilbert 2D space-filling curve**，得到 N=W×H 个像素位置的 1D 排列
   （相邻像素在 2D 空间上也相邻 → 抗压缩）。
2. 取位移 `offset = round(offset_factor × N)`。
3. **混淆**：`output[curve[j]] = input[curve[j - offset]]`，j=(i+offset)%N
4. **解混淆**：反向，`output[curve[i]] = input[curve[i + offset]]`
5. 两者互为完美逆操作 — **PNG 无损路径下可字节级还原原图**。
6. JPEG 0.95 重压缩链路下还原的图与原图平均像素差 < 3（与原 HTML 页一样的质量）。

## 典型用法

```
[LoadImage] ──image──┐
                     ▼
       [GilbertImageObfuscate]   mode=obfuscate
                     │
                     ▼
                 [SaveImage]        # 保存 PNG / WebP（无损）
                     │
              (传到论坛/其它平台，
              平台很可能重压缩)
                     │
[LoadImage] ──image──┘          重新载入
                     ▼
       [GilbertImageObfuscate]   mode=deobfuscate
        offset_factor = 相同值
                     │
                     ▼
                 [PreviewImage]
```

## 性能

- 256×256 浮点 tensor：混淆首调 ~60 ms（含曲线生成），后续命中缓存 ~1 ms。
- 1024×1024: 首调约 1–2 秒（建议先在节点上勾 `verbose` 看耗时）。
- `LRU cache` 32 entry：相同 (W, H, offset_factor) 自动复用。

## 边界与一致性

- `offset_factor = 0` 或 `1` → 恒等映射（占位 / 测试用）。
- 混淆与解混淆使用**相同 `offset_factor`** 才能还原；反之会得到另一张错位图（一般仍可视但不与原图一致）。
- 通道数无关：RGB / RGBA 都支持（按像素整体移动，不拆分通道）。
- Batch B>1 也支持：每个 sample 独立混淆，再统一缓存命中。

---

## 两个输出节点（混淆版）

除了上面的核心混淆节点，还提供了两个**带混淆功能的输出节点**——参考了 ComfyUI 内置 ``SaveImage`` / ``PreviewImage`` 的样式，把混淆和输出合二为一。

### 🌀 混淆并保存 (Gilbert 2D)

节点菜单 → **image/obfuscate → 🌀 混淆并保存 (Gilbert 2D)**

参考内置 ``SaveImage``：先对 IMAGE 做 Gilbert 2D 混淆，再写入 ComfyUI/output 目录并预览。

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `images` | IMAGE | (必填) | 待混淆并保存的图片 BHWC float32 张量 |
| `mode` | COMBO | `obfuscate` | `obfuscate` = 混淆、`deobfuscate` = 解混淆 |
| `filename_prefix` | STRING | `ComfyUI_mosaic` | 保存前缀,支持 `%date:yyyy-MM-dd%` 等格式化标记 |
| `offset_factor` | FLOAT (0–1) | `0.6180…` ⬅ 黄金比例 | 同上 |
| `with_metadata` | BOOLEAN | False | True = 把 prompt 写入 PNG 元数据(便于追溯,但 prompt 会暴露)|
| `verbose` | BOOLEAN | False | 控制台打印耗时 |

输出: ``(IMAGE, ``)``,passthrough 是已混淆图。

**与主混淆节点的差别**: 主节点只把混淆后的图透传出来供你后续拼接;这个节点**直接落盘 + 渲染预览**,适合"混淆完发社交媒体"这种场景。

**小心 prompt 泄露**: ``with_metadata`` 默认 False 的原因是混淆后的图本来就该看不出原内容,如果连 prompt 都写进 PNG 元数据,等于告诉别人你在调什么 prompt。True 仅在你确认环境安全时打开。

### 🌀 混淆并预览 (Gilbert 2D)

节点菜单 → **image/obfuscate → 🌀 混淆并预览 (Gilbert 2D)**

参考内置 ``PreviewImage``：先做混淆,再写到 ComfyUI/temp 目录仅在 UI 渲染,**不写入 output**。

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `images` | IMAGE | (必填) | 待混淆并预览的图片 |
| `mode` | COMBO | `obfuscate` | `obfuscate` / `deobfuscate` |
| `offset_factor` | FLOAT (0–1) | `0.6180…` | 同上 |
| `verbose` | BOOLEAN | False | 控制台打印耗时 |

不接收 `filename_prefix` / `with_metadata`——预览就是预览,没必要拼这些。

**内部实现**: 继承自 ``GilbertImageObfuscateSave``,只重写 ``__init__``(``output_dir`` 改成 temp,``prefix_append`` 改成 ``_temp_xxxxx``,``compress_level`` 改成 1),其余逻辑一改即一致。

## 快速起点:三个节点同时上墙

```
[LoadImage] ──image──┐
                     ├───→ [GilbertImageObfuscate]      mode=obfuscate
                     ├───→ [GilbertImageObfuscateSave]   mode=obfuscate  ← 直接落盘混淆图
                     └───→ [GilbertImageObfuscatePreview] mode=obfuscate ← 仅预览

然后别人拿到混淆图:
[LoadImage] ──image──┐
                     └───→ [GilbertImageObfuscateSave]   mode=deobfuscate (同 offset_factor)
                                                          └── 还原的原图
```

混淆/解混淆使用**相同 ``offset_factor``**(默认黄金比例)才能字节级还原。

---

# 👢 踩泥玩耍提示词 (过膝靴/雨靴)

ComfyUI 自定义节点 —— 一键生成"女角色穿 sleek 过膝长靴 / 过膝雨靴，在雨里踩泥玩耍"的提示词。

## 节点

**节点菜单 → text/prompt → 👢 踩泥玩耍提示词 (过膝靴/雨靴)**

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `靴子类型` | COMBO | 🎲 随机 | `过膝长靴` / `过膝雨靴`(雨靴带 **HUNTER** 品牌字) |
| `靴子颜色` | COMBO | 🎲 随机 | 带色块的中文颜色列表，或选 `自定义` 填 `自定义靴子颜色` |
| `靴子材质` | COMBO | 🎲 随机 | 与靴子手套提示词生成器共用材质库：`无` / `真皮` / `绒面` / `玻璃` / `橡胶` / `闪亮漆皮` / `亚光漆皮` / `乳胶` / `PVC`；选随机时从 8 种实际材质里抽（不含 `无`），多人时每人各自随机 |
| `靴子外衬` | COMBO | 无 | `无` / `白色毛绒外衬`（句尾加 `featuring white fur cuffs`） |
| `手套` | COMBO | 戴 | `戴` / `不戴`（选随机时 60% 戴）；具体写法由 `手套模式` 决定 |
| `手套模式` | COMBO | 默认 | `默认` = 固定输出你最初给的亮面乳胶手套原句，不带颜色、不跟材质；`跟随材质` = 加厚过肘手套，材质跟着对应角色的靴子走（靴子材质为 `无` 时兜底厚亮面乳胶） |
| `手套颜色` | COMBO | 与靴子同色 | 只在 `手套模式=跟随材质` 时生效：`与靴子同色` / 随机 / 指定 / 自定义 |
| `人数` | COMBO | 1 人 | `1 人` / `2 人` / `3 人` / 🎲 随机 |
| `种族` | COMBO | 🎲 随机 | 人类、精灵、黑暗精灵、恶魔、魅魔、猫娘、提夫林…… |
| `肤色` | COMBO | 白皙 | 正常肤色：白皙 / 浅肤色 / 中等肤色 / 小麦色 / 橄榄色 / 棕色 / 深肤色 |
| `衣服` | COMBO | 🎲 随机 | 乳胶紧身衣、雨衣、短裤、裙子、水手服、水兵月服、魔法少女服、女仆服、魅魔礼服、修女服、旗袍、乳胶护士服、体育课服、日式体育服、军装连衣裙……（**不含长裤**） |
| `多人服装` | COMBO | 统一服装 | 多人时**只统一衣服**，其余颜色/手套/姿态仍按各自随机 |
| `背景` | COMBO | 🎲 随机 | 19 个场景：下雨 / 泥地为主，另有阳光沙滩、抽干水的脏泳池、雨后学校操场 |
| `动作` | COMBO | 🎲 随机 | 9 个直腿站姿：踩水坑、深泥里跋涉、踢起泥水、迎面走来、站定看靴、单腿前伸、踮脚站泥、转身甩泥、叉腿站稳（**没有蹲姿、膝盖不弯**） |
| `构图` | COMBO | 全身 | 全身 / 七分身 / 仰拍全身 / 背影全身 |
| `前缀` / `后缀` | STRING | 空 | 前置质量词 / 追加镜头词 |
| `种子` | INT | 0 | 同一个种子生成同一套组合 |
| `使用成品动漫角色` | COMBO | 否 | 选 `是` 时不生成种族 / 肤色 / 衣服，靴子和手套也不带颜色；背景 / 动作 / 构图照旧 |

自定义输入：`自定义靴子颜色` / `自定义手套颜色` / `自定义种族` / `自定义肤色` / `自定义衣服` / `自定义背景`，**只有对应项选了 `自定义` 才读取**；留空时种族兜底为 `woman`、皮肤兜底为 `fair skin`，其余段落直接省略。

输出：`STRING`(prompt)，接 `CLIPTextEncode` 正面，或先串 **Multi Text Concat** 混自己的段落。

## 固定骨架

靴子的材质配置和句式已经和下方 **👢 靴子手套提示词生成器** 对齐，两边共用 `boot_materials.py` 里的同一套材质库：颜色、材质形容词直接贴在 `thigh-high boots` / `thigh-high rain boots` 前面；第二句统一成 `a single continuous ... from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners`，再按材质追加独有质感句。

材质选 `无` 时的两句基句：

```
wearing sleek {color}thigh-high boots with a smooth, uninterrupted surface. The boots are a single continuous material from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners.

wearing sleek {color}thigh-high rain boots with a smooth, uninterrupted surface. The boots are a single continuous piece of glossy molded rubber from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The visible brand text "HUNTER" appears on the boot fronts. The seamless shaft has a wet-look sheen.

wearing {color}{手套材质} full-finger elbow gloves, fully covering the hands, extending past the elbows.
```

材质与下方生成器的映射表完全一致：真皮 = `waxed leather` 柔光 + 细纹理；绒面 = `soft brushed suede` 哑光绒感；玻璃 = `transparent clear glass` 透明玻璃 + 清脆折射；橡胶 = `glossy molded rubber` 硬质厚实一体成型、无拉链无缝合、不带水珠；闪亮漆皮 = `shiny patent leather` 镜面高光；亚光漆皮 = `matte patent leather` 柔雾低光泽 + 漆面质感；乳胶 = `glossy latex` 紧贴 + 亮面反光；PVC = `transparent plastic PVC` 透明塑胶靴方向，不追加额外句。`靴子外衬` 选白色毛绒外衬时句尾加 `, featuring white fur cuffs`。手套材质直接复用同一套并加厚：`无`/`乳胶` -> `thick opaque glossy latex`、真皮 -> `thick opaque waxed leather`、绒面 -> `thick opaque soft brushed suede`、玻璃 -> `thick transparent clear glass`、橡胶 -> `thick opaque glossy molded rubber`、闪亮漆皮 -> `thick opaque shiny patent leather`、亚光漆皮 -> `thick opaque matte patent leather`、PVC -> `thick transparent PVC`。

过膝雨靴无论选什么材质，都保留 HUNTER 品牌字和 `wet-look sheen`；两种靴型都只出过膝长度（`thigh-high ... from thigh to toe`），不写 `knee-high` 或中筒描述。

动作行里还会再提一次 `tall thigh-high boots`，等于在整段提示词里出现两次，提高靴子占比。

输出顺序：`prefix` → 人物 → 靴子 → 手套 → 动作 → 背景 → `suffix`。

每个 seed 决定靴子类型、颜色、材质、种族、肤色、场景等组合，同一个 seed 可复现。

| 手套 | 加厚简化写法 |
|---|---|
| 提示词 | `wearing {color}{手套材质} full-finger elbow gloves, fully covering the hands, extending past the elbows.` |
| 例子 | 黑色 + 橡胶靴 -> `wearing black thick opaque glossy molded rubber full-finger elbow gloves, fully covering the hands, extending past the elbows.`；材质为 `无` -> `wearing black thick opaque glossy latex full-finger elbow gloves, fully covering the hands, extending past the elbows.` |
| 要点 | 颜色 + 跟靴子相同的材质 + `thick opaque`（玻璃 / PVC 只加 `thick`）+ 重新加回 `full-finger` + `fully covering the hands` 强调整只手（含全部手指）被厚手套包住；仍然不写指甲 / 爪子 / 指尖等词。`thick + opaque` 同时让指甲形状不会透出来 |

## 输出示例 (seed=3)

```
full body, 1girl, solo, adult dryad, vines and leaves in her hair, fair skin, dressed in a black nun habit with a high side slit, white coif and veil
wearing sleek ivory matte patent leather thigh-high boots with a soft, diffused low-gloss sheen and a sleek lacquered surface. The boots are a single continuous piece of matte patent leather from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The matte patent leather has a sleek lacquered finish with a soft, understated luster and gentle diffused highlights.
wearing ivory thick opaque matte patent leather full-finger elbow gloves, fully covering the hands, extending past the elbows.
spinning in place with her skirt flaring out, her tall thigh-high boots sending mud flying
in a schoolyard after the rain, wet running track and muddy puddles, chain-link fence and school building in the background, light drizzle
```

## 多人模式

`人数` 选 2 或 3 时，第一行变成 `2girls` / `3girls`，每个角色单独占一行，用 `the first/second/third girl` 点名，**这一行里包含她自己的种族、肤色、衣服、靴子、手套、动作**：

```
full body, 2girls
the first girl: adult fox girl, fox ears, fluffy tail, fair skin, dressed in a long coat and a sleeveless turtleneck. Wearing sleek yellow waxed leather thigh-high rain boots with a soft leather sheen, fine natural grain and a smooth, uninterrupted surface. The boots are a single continuous piece of genuine waxed leather from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The visible brand text "HUNTER" appears on the boot fronts. The seamless shaft has a wet-look sheen. The waxed leather has a soft, understated sheen and a fine natural grain. Wearing yellow thick opaque waxed leather full-finger elbow gloves, fully covering the hands, extending past the elbows. Spinning in place with her skirt flaring out, her tall thigh-high boots sending mud flying
the second girl: adult demon girl, small horns, long thin tail, fair skin, dressed in a long coat and a sleeveless turtleneck. Wearing sleek tan waxed leather thigh-high rain boots with a soft leather sheen, fine natural grain and a smooth, uninterrupted surface. The boots are a single continuous piece of genuine waxed leather from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The visible brand text "HUNTER" appears on the boot fronts. The seamless shaft has a wet-look sheen. The waxed leather has a soft, understated sheen and a fine natural grain. Wearing tan thick opaque waxed leather full-finger elbow gloves, fully covering the hands, extending past the elbows. Kicking muddy water with her tall thigh-high boots, dark splashes flying through the air
in an abandoned construction site in the rain, churned mud, deep puddles, raindrops on the camera lens
```

- `multi_clothing = 统一服装`：**只统一「衣服」这一项**（上面两人都是长风衣 + 高领衫），靴子材质、靴子颜色、手套、动作照旧每人各自随机；
- `multi_clothing = 各自随机`：连衣服也每人抽一套；
- 任何一项**只要选了具体值就全队共用**（比如靴子材质锁定 `真皮`，两个人就都是真皮靴；靴子颜色锁定 `⬛ 黑色` 就都是黑靴）；
- 背景是共用一个，多人时里面的 `her` 会自动换成 `their`。

## 成品角色模式

`使用成品动漫角色` 选 `是` 时，种族 / 肤色 / 衣服三行整段不生成，靴子和手套也去掉颜色词，只留 `1girl, solo` 和装备，适合角色已经在别处固定好（角色 tag、LoRA、参考图）的场合：

```
full body, 1girl, solo
wearing sleek glossy molded rubber thigh-high rain boots with a stiff, thick one-piece construction that holds a straight rigid shaft without any folds, with bright specular highlights and a smooth, uninterrupted surface. The boots are a single continuous piece of hard molded rubber from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The visible brand text "HUNTER" appears on the boot fronts. The seamless shaft has a wet-look sheen. The seamless one-piece rubber construction has no seams, no stitches, no zippers, no laces and no visible fasteners; the thick glossy rubber is stiff enough to keep the shaft straight and crease-free, like classic hard molded rain boots.
wearing matching thick opaque glossy molded rubber full-finger elbow gloves, fully covering the hands, extending past the elbows.
walking toward the camera through the mud, mud splattered across her tall thigh-high boots
in a schoolyard after the rain, wet running track and muddy puddles, chain-link fence and school building in the background, light drizzle
```

- `靴子颜色` / `手套颜色` / `种族` / `肤色` / `衣服` / `多人服装` 在这个模式下全部不生效；
- 靴子类型、`靴子材质`、`靴子外衬` 仍然生效（上面示例是过膝雨靴 + 橡胶）；背景、动作、构图、前缀后缀照旧生效，`手套` 选 `不戴` 时不生成手套行。

## 用法

- 选项全是中文。颜色项显示成 `⬛ 黑色`，实际写进提示词的仍是英文 `black`——色块和中文只用于界面。
- 靴子颜色和手套颜色共用同一套色板，`手套颜色` 默认 `与靴子同色`，多人时每人的手套跟她自己的靴子同色。
- `靴子材质` 默认 🎲 随机，从 真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC 八种实际材质里抽（不含 `无`），多人时每人各自随机；想固定就选具体材质，想不指定材质就选 `无`。`靴子外衬` 默认 `无`，选 `白色毛绒外衬` 时句尾加 `, featuring white fur cuffs`。
- 皮肤只从 7 种正常肤色里挑，默认 `白皙`，种族条目本身不再写死紫皮、绿皮、半透明身体；想还原异色皮肤就把 `肤色` 选 `自定义` 自己填。
- 手套默认 `戴`。`手套模式` 默认 `默认`：固定输出你最初给的亮面乳胶手套原句 `wearing full-finger latex elbow gloves, glossy shiny latex with strong reflective highlights, extending past the elbows.`，不带颜色、不跟材质，`手套颜色` 不生效。`手套模式=跟随材质` 时才是加厚过肘款 `wearing {颜色}{手套材质} full-finger elbow gloves, fully covering the hands, extending past the elbows.`：材质跟着对应角色的靴子走（靴子材质为 `无` 时兜底 `thick opaque glossy latex`，也就是厚亮面乳胶）；多人各自随机材质时，每人的手套跟随自己的靴子材质，颜色仍按 `手套颜色` 单独控制。不戴就选 `不戴`，那一行直接省略。
- 衣服里没有长裤（牛仔裤 / 皮裤 / 工装裤都已删掉），要裤子就 `衣服` 选 `自定义` 填 `自定义衣服`。
- 背景 19 个，除雨天泥地外还有 `阳光沙滩`、`抽干水的脏泳池`、`雨后学校操场`；沙滩带湿沙和浅泥水坑、操场的跑道带泥水坑，和踩水动作不打架。
- 靴子还是偏短、或者又出袜子，负面里补 `knee boots, kneehighs, thighhighs, thigh-high socks, stockings`；正面把 `thigh-high` 换成 `thigh`（`自定义衣服` 那类手写场景里）也能压袜子先验。
- `种子` 控件在 UI 上默认每次队列随机；想复现某张图，把那次图的种子切回 `fixed` 即可。
- 每段一行，方便在 Multi Text Concat 里按行拼；不想要背景时把 `背景` 设成 `自定义` 并留空。

---

# 👢 靴子手套提示词生成器 (BootsGlovesPrompt)

参考 `图生提示词生图MOSS.json` 里的「靴子手套提示词」子图：原本是布尔开关 + 多份手写文本 + `textIndexSwitch` 切换，这里改成下拉选项直接拼句子。不依赖联网、模型或 LoRA，纯文本节点。

**节点菜单 → text/prompt → 👢 靴子手套提示词生成器**

| 参数 | 类型 | 默认 | 说明 |
|------|------|------|------|
| `总开关` | BOOLEAN | 开 | 放在最上面；关闭后两个文本输出都返回空字符串，布尔输出为 `False` |
| `靴子类型` | COMBO | 大腿靴 | `大腿靴` / `雨靴` / `HUNTER雨靴` / `透明靴` / `骑士靴` |
| `颜色` | COMBO | 跟着衣服搭配 | 纯下拉，带色块预览；顺序：跟着衣服搭配 → ⬛ 黑色 → ⬜ 白色 → 其余 26 色。默认不写死颜色，生成 `that match her outfit` |
| `材质` | COMBO | 无 | `无` / `真皮` / `绒面` / `玻璃` / `橡胶` / `闪亮漆皮` / `亚光漆皮` / `乳胶` / `PVC` |
| `外衬` | COMBO | 无 | `无` / `白色毛绒外衬`（句尾加 `featuring white fur cuffs`） |
| `手套` | COMBO | 有 | `有` / `无`；选 `无` 不输出手套句，具体写法由 `手套模式` 决定 |
| `手套模式` | COMBO | 默认 | `默认` = 固定输出你最初给的亮面乳胶手套原句，不跟材质、不带颜色；`跟随材质` = 加厚过肘手套，材质跟着靴子材质走（材质随机时跟着随机结果；`无` 时兜底厚亮面乳胶） |
| `材质随机` | BOOLEAN | 关 | 打开后每次调用从 8 种具体材质里随机抽一个（不含 `无`），上面的 `材质` 被忽略 |
| `胸部大小` | COMBO | 不指定 | `不指定` / `平胸` / `小胸` / `中等` / `大胸` / `巨乳` / `爆乳`；默认不输出任何胸部相关提示词，选择后只在 `合并提示词` 中追加对应英文：`flat chest` / `small breasts` / `medium breasts` / `large breasts` / `huge breasts` / `gigantic breasts` |

输出接口（共 3 个）：

- **输出 0 — 靴子提示词 (STRING)**：两句（雨靴 / HUNTER雨靴 / 透明靴会多一句材质或筒长细节；骑士靴会多一句大腿靴筒长 + 圆头厚底的现实骑行靴风格说明），末尾统一追加 `, no laces, no zippers`
- **输出 1 — 总开关 (BOOLEAN)**：透传输入的总开关状态；总开关打开为 `True`，关闭为 `False`。原来的手套提示词独立输出已移除，这个位置现在是布尔输出
- **输出 2 — 合并提示词 (STRING)**：靴子提示词 +（可选的胸部大小描述）+ 手套提示词连成一段（有手套时在最后补句号再接手套句），直接喂 CLIPTextEncode。`手套=有` 时手套提示词仍按 `手套模式=默认/跟随材质` 拼进合并结果，只是不再单独输出；`胸部大小=不指定` 时与原来一致；选 `大胸` 且戴手套时示例：`... with no visible fasteners, no laces, no zippers, large breasts. Wearing ...`

## 默认输出

```
all girl wearing sleek thigh-high boots that match her outfit, with a smooth, uninterrupted surface. The boots are a single continuous material from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners, no laces, no zippers
```

指定黑色 + 真皮（材质词紧贴靴子 + 皮革独有质感）：

```
all girl wearing sleek black waxed leather thigh-high boots with a soft leather sheen, fine natural grain and a smooth, uninterrupted surface. The boots are a single continuous piece of genuine waxed leather from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The waxed leather has a soft, understated sheen and a fine natural grain, no laces, no zippers
```

绒面（soft brushed suede，哑光绒感）：

```
all girl wearing sleek black soft brushed suede thigh-high boots with a soft matte finish, a velvety napped texture and a smooth, uninterrupted surface. The boots are a single continuous piece of genuine suede from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The suede has a soft, napped velvet-like surface with a diffused matte sheen and subtle tonal shading, no laces, no zippers
```

玻璃（transparent clear glass，透明玻璃 + 折射）：

```
all girl wearing sleek transparent clear glass thigh-high boots with a crystal-clear transparent look, crisp glassy reflections and sharp refractions, with a smooth, uninterrupted surface. The boots are a single continuous piece of clear glass from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The transparent glass is hard and smooth, with bright glass reflections, crisp refracted light and subtle rainbow highlights along the edges, no laces, no zippers
```

指定黑色 + 橡胶（硬质模压一体成型，无拉链无缝合，不写水珠）：

```
all girl wearing sleek black glossy molded rubber thigh-high boots with a stiff, thick one-piece construction that holds a straight rigid shaft without any folds, with bright specular highlights and a smooth, uninterrupted surface. The boots are a single continuous piece of hard molded rubber from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The seamless one-piece rubber construction has no seams, no stitches, no zippers, no laces and no visible fasteners; the thick glossy rubber is stiff enough to keep the shaft straight and crease-free, like classic hard molded rain boots, no laces, no zippers
```

雨靴（默认材质无 = 高光模压橡胶 + 光滑亮面）：

```
all girl wearing sleek thigh-high rain boots that match her outfit, with a smooth, uninterrupted surface. The boots are a single continuous piece of glossy molded rubber from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The seamless shaft has a wet-look sheen, no laces, no zippers
```

HUNTER雨靴（默认 = 及膝筒长 + 高光模压橡胶 + 靴面 HUNTER 品牌字）：

```
all girl wearing sleek knee-high rain boots that match her outfit, with a smooth, uninterrupted surface. The boots are a single continuous piece of glossy molded rubber from knee to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The shafts are knee-high and reach the knee, with the visible brand text "HUNTER" on the boot fronts and a glossy wet-look sheen, no laces, no zippers
```

PVC（塑胶透明靴方向，不追加额外句）：

```
all girl wearing sleek black transparent plastic PVC thigh-high boots with a glassy plastic shine, a see-through translucent look and a smooth, uninterrupted surface. The boots are a single continuous piece of transparent PVC from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners, no laces, no zippers
```

透明靴（默认 = 透明 PVC + 彩虹折射）：

```
all girl wearing sleek transparent thigh-high boots that match her outfit, with a smooth, uninterrupted surface. The boots are a single continuous piece of transparent PVC from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The see-through shaft creates subtle rainbow refractions and sparkling highlights, no laces, no zippers
```

骑士靴（大腿靴筒长 + 现实世界马术/街头风 riding boots 的圆头厚底特征，不是西幻盔甲骑士）：

```
all girl wearing sleek thigh-high riding boots that match her outfit, with a round toe, a thick chunky sole and a smooth, uninterrupted surface. The boots are a single continuous material from thigh to toe, pull-on style, fully enclosing the feet, with no visible fasteners. The shafts are thigh-high and reach the upper thighs, and the round toe and thick chunky sole give the boots the look of real-world casual riding boots, no laces, no zippers
```

## 材质映射

材质不再只是孤零零一个单词：**形容词直接贴在靴子前面**，第一句写表面光泽与成型方式，第二句写材质本体，真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶还会再补一句该材质独有的质感；PVC 不补句，直接走透明塑胶靴方向。真皮和橡胶的对比最明显——真皮是 `waxed leather` 柔光 + 细纹理，橡胶是 `glossy molded rubber` 硬质厚实一体成型、无拉链无缝合、笔直筒型，绒面是 `soft brushed suede` 哑光绒感，玻璃是 `transparent clear glass` 透明折射。亚光漆皮与闪亮漆皮的区别：闪亮漆皮是 `shiny patent leather` + 镜面高光 `mirror-like shine`；亚光漆皮是 `matte patent leather` + 柔雾低光泽 `soft, diffused low-gloss sheen` + `sleek lacquered surface`，末尾只写柔和漫反射高光，不出现 `mirror-like` / `ultra-glossy` / `sharp specular`。

| 选项 | 贴在靴子前 | 第一句表面描述 | 第二句材质 | 末尾质感句 |
|------|-----------|----------------|------------|------------|
| 无 | （不写） | `a smooth, uninterrupted surface` | 大腿靴 / 骑士靴：`a single continuous material`；雨靴 / HUNTER雨靴：`glossy molded rubber`；透明靴：`transparent PVC` | 无 |
| 真皮 | `waxed leather` | `a soft leather sheen, fine natural grain ...` | `genuine waxed leather` | `The waxed leather has a soft, understated sheen and a fine natural grain.` |
| 绒面 | `soft brushed suede` | `a soft matte finish, a velvety napped texture ...` | `genuine suede` | `The suede has a soft, napped velvet-like surface with a diffused matte sheen and subtle tonal shading.` |
| 玻璃 | `transparent clear glass` | `a crystal-clear transparent look, crisp glassy reflections and sharp refractions ...` | `clear glass` | `The transparent glass is hard and smooth, with bright glass reflections, crisp refracted light and subtle rainbow highlights along the edges.` |
| 橡胶 | `glossy molded rubber` | `a stiff, thick one-piece construction that holds a straight rigid shaft without any folds ...` | `hard molded rubber` | `The seamless one-piece rubber construction has no seams, no stitches, no zippers, no laces and no visible fasteners; the thick glossy rubber is stiff enough to keep the shaft straight and crease-free, like classic hard molded rain boots.` |
| 闪亮漆皮 | `shiny patent leather` | `a mirror-like shine, sharp specular highlights ...` | `patent leather` | `The patent leather has an ultra-glossy, almost mirror-like shine with crisp bright reflections.` |
| 亚光漆皮 | `matte patent leather` | `a soft, diffused low-gloss sheen and a sleek lacquered surface` | `matte patent leather` | `The matte patent leather has a sleek lacquered finish with a soft, understated luster and gentle diffused highlights.` |
| 乳胶 | `glossy latex` | `a skin-tight fit, bright rubbery highlights ...` | `latex` | `The glossy latex hugs her legs tightly like a second skin and shows bright rubbery highlights.` |
| PVC | `transparent plastic PVC` | `a glassy plastic shine, a see-through translucent look ...` | `transparent PVC` | 无（不追加额外句，只改既有描述） |

橡胶材质本身刻意**不写** `water droplets`；雨靴的 `The seamless shaft has a wet-look sheen.` 和 HUNTER雨靴的 `glossy wet-look sheen` 保持原样（已还原），不再改动。

## 说明

- 颜色、材质、外衬、手套、手套模式都是互相独立的下拉选项，任意组合都会生成完整句子（5 种靴型 × 9 种材质 × 2 种外衬 × 2 种手套 × 2 种手套模式 × 29 种颜色 = 10440 种组合实测通过）。
- `材质随机` 是节点最底部的布尔开关，默认关闭。打开后每次调用从 `真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶 / PVC` 八种里随机抽一个（不含 `无`），`材质` 下拉的值被忽略；`IS_CHANGED` 在开启时返回 `nan`，所以同一套参数反复点队列也会每次重新随机，不会被 ComfyUI 缓存。关闭时行为与之前完全一致。
- 选 `无`（大腿靴）时输出与最初的目标句式逐字一致；选真皮 / 绒面 / 玻璃 / 橡胶 / 闪亮漆皮 / 亚光漆皮 / 乳胶时会多一句材质质感句，所以提示词会变长，这是为了让模型真正画出区别。PVC 不追加额外句，只把既有句子改写成透明塑胶靴方向（`transparent plastic PVC` + `transparent PVC` + 透视感描述）；和 `透明靴` 类型叠加时不会出现重复的 `transparent transparent`。`玻璃` 贴靴子前的形容词自带 `transparent`，和 `透明靴` 叠加时同样会自动去掉多余的 `transparent`。
- `骑士靴` 改成“大腿靴 + 骑士靴特征”的写法：主体是 `thigh-high riding boots`、`from thigh to toe`，并写明 `The shafts are thigh-high and reach the upper thighs`；骑士靴特征固定为 `a round toe, a thick chunky sole` 和 `the look of real-world casual riding boots`，全文不出现 knee / knight / armor / medieval 等西幻或及膝词。材质、颜色、外衬照旧生效。`丝绸` 材质已按反馈去掉。
- 手套模式：`默认` 固定输出原版亮面乳胶手套句，不跟材质、不带颜色；`跟随材质` 使用 `GLOVE_MATERIALS` 直接映射靴子材质（`无` 和 `乳胶` 都是 `thick opaque glossy latex`，其余跟靴子同一个材质并统一加 `thick`，不透明材质再加 `opaque`，玻璃 / PVC 不加 `opaque`；亚光漆皮手套对应 `thick opaque matte patent leather`）。
- `HUNTER雨靴` 全程只写 `knee-high`、`from knee to toe`、`shafts ... reach the knee`，不含 `thigh`；品牌文案固定为 `visible brand text "HUNTER" on the boot fronts`。材质选其它值时只替换材质词，筒长仍是及膝。
- 透明靴没有写死 `cptb0` 触发词；如果工作流里挂了 `ClearPointedToeBoots` LoRA，可以在下游拼上触发词。
- 外衬 `白色毛绒外衬` 会加在第二句句尾 `, featuring white fur cuffs`，和子图里的写法一致。


---

# 😊 角色表情提示词补充 (3女1男)

专门给角色 prompt 补充表情描述的纯文本节点：中文下拉选表情，英文原样输出，不依赖负面提示词，不需要加载模型。

**节点菜单 → text/prompt → 😊 角色表情提示词补充 (3女1男)**

当前保留十三组表情提示词（后续再加新条目时，只需往 `expression_prompt.py` 的 `EXPRESSIONS` 里添加；潮红组固定放在最后，随机权重为其他表情的 1/3）：

| 中文选项 | 输出英文提示词 |
|---|---|
| `高冷/漠视/阴沉` | `cold expression, deadpan, emotionless, disdainful look, looking down at viewer, shadow over eyes, glowing blue eyes, expressionless face, indifferent, aloof, slightly parted lips, intimidating gaze` |
| `狂气/病娇/愉悦` | `manic grin, crazy smile, yandere expression, glowing red eyes, sadistic pleasure, malicious smirk, looking at viewer, eye shadow, ecstatic, unhinged` |
| `高傲/鄙夷/厌恶` | `haughty expression, arrogant, contemptuous, disgusted look, looking down at viewer, chin raised, shadow over eyes, narrowed eyes, furrowed brow, wrinkled nose, upper lip curled in disgust, deep frown, downturned mouth, corners of mouth pulled down, mouth twisted into a grimace, gritted teeth in disgust, scowl, aloof` |
| `魅魔姐姐/邪恶魅惑/爱心眼` | `mature woman, older sister type, wicked seductive smile, evil alluring grin, heart-shaped pupils, pink hearts in eyes, glowing pink eyes, half-lidded eyes, looking at viewer, flushed cheeks, rosy blush, teasing expression, seductive gaze` |
| `鼓脸/微怒/埋怨` | `puffed cheeks, pouting lips, small frown, slightly furrowed brows, mildly angry expression, sulky pout, grudging resentful look, half-lidded eyes, downward glance, light blush, grumpy face` |
| `开怀大笑` | `hearty laugh, open-mouth laugh, wide toothy smile, wide open eyes, bright sparkling eyes, raised cheeks, raised eyebrows, joyful expression, looking at viewer, lively, cheerful` |
| `泪眼/委屈/无措` | `wide open eyes, teary eyes, eyes welling with tears, glistening tears, concentric ringed pupils, raised inner eyebrows, furrowed brows, heavy blush, full-face blush, rosy cheeks, sweatdrops, sweat beading on her face, small wavy mouth, trembling lips, downturned mouth corners, flustered expression, distressed look, shocked and overwhelmed, staring at viewer` |
| `泪眼/惊惶/颤抖` | `wide open eyes, teary eyes, eyes welling with tears, glistening tears, prominent spiral eyes, hypnotic swirling spiral pupils, bold thick spiral pattern across both irises, dizzy spiral gaze, raised inner eyebrows, furrowed brows, heavy blush, full-face blush, rosy cheeks, sweatdrops, sweat beading on her face, small wavy mouth, trembling lips, downturned mouth corners, flustered expression, distressed look, shocked and overwhelmed, staring at viewer` |
| `冷眼/无语/呆滞` | `jitome, flat upper eyelids, listless eyes, apathetic look, half-closed eyes, half-lidded eyes, dead eyes, bored, unimpressed, blank stare, flat expression, open mouth, small open mouth, oval mouth, slightly parted lips, relaxed eyebrows, light blush, looking at viewer` |
| `狂赌之渊/病娇狂气/潮红愉悦` | `glowing red eyes, red eye glow, yandere expression, manic grin, wide open eyes, crazy smile, unhinged, heavy blush, flushed face, ecstatic expression, euphoric pleasure, sadistic delight, open-mouth laugh, intense gaze, looking at viewer, glossy lips` |
| `羞耻/潮红/失神` | `heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute` |
| `羞耻/潮红/失神（跳蛋版）` | `heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute, small wireless remote control held in her hand with her finger pressing the button, intense vibration effect around her hips, strong visible vibration waves and trembling lines around her lower body, love juice flowing down her thighs, glistening clear liquid trailing down her inner thighs` |
| `羞耻/潮红/失神（假肉棒版）` | `heavy blush, full-face blush, embarrassed, flustered, shy, one eye closed, half-lidded eyes, teary eyes, pink eyes, small open mouth, panting, drooling, saliva trail, sweatdrops, dazed expression, ecstatic, trembling, overwhelmed, cute, deep internal pressure pushing upward inside her, clearly visible rounded bulge just below her navel under the dress, dress stretched taut over the rounded bulge, soft fabric folds radiating around the bulge, strong rhythmic vibration waves under the fabric, visible motion lines around her lower belly, quivering lower abdomen, love juice flowing down her thighs, glistening clear liquid trailing down her inner thighs` |

## 参数

| 参数 | 说明 |
|---|---|
| `总开关` | BOOLEAN，默认开。关闭时直接输出空字符串，忽略所有表情选择和随机开关 |
| `女1表情` / `女2表情` / `女3表情` | 三位女角色各自的表情，中文下拉，默认 `不指定`（不输出这一位） |
| `女1随机` / `女2随机` / `女3随机` | 每个女角色表情旁的独立开关，默认固定；打开后每次队列从当前十三组表情里随机抽一个，忽略左边的下拉值；3 个潮红表情的各自随机权重为其他表情的 1/3 |
| `男1表情` | 男角色的表情，同一套中文下拉，默认 `不指定` |
| `男1随机` | 男角色表情旁的开关，默认固定；打开后每次随机抽一个 |

当前最多 3 名女角色 + 1 名男角色同时输出；不指定则跳过。输出一个 `STRING`：`表情提示词`。

- 每个选中的槽输出一行：`The first girl: <英文提示词原句>`；男角色固定用 `The man: <英文提示词原句>`。
- **不输出左右侧描述**（如“左侧女性 / 右侧女性”），只输出上面的英文表情提示词本身；槽位用 `The first/second/third girl`、`The man` 标识。
- 任意随机开关启用且总开关打开时，`IS_CHANGED` 返回 `nan`，保证每次队列重新抽；总开关关闭时不会触发随机。
- 全部 `不指定` 且没有开启随机时输出空字符串。

## 输出示例

选择：`女1表情=高冷/漠视/阴沉`、`女2表情=狂气/病娇/愉悦`、其他不指定：

```
The first girl: cold expression, deadpan, emotionless, disdainful look, looking down at viewer, shadow over eyes, glowing blue eyes, expressionless face, indifferent, aloof, slightly parted lips, intimidating gaze
The second girl: manic grin, crazy smile, yandere expression, wide toothy smile, glowing red eyes, sadistic pleasure, malicious smirk, looking at viewer, eye shadow, ecstatic, unhinged
```

建议把 `表情提示词` 接到 **Multi Text Concat** 或 `StringConcatenate`，放在角色/服装/靴子描述后面一起送进正向提示词。
