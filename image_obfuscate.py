# -*- coding: utf-8 -*-
"""
Image Obfuscate / Deobfuscate - 基于 Gilbert 2D 空间填充曲线的图片混淆

参考 https://xfqtphx.netlify.app/ (saved as "小番茄图片混淆.html") 的 JavaScript 算法。

算法核心:
  - 用 Gilbert 2D space-filling curve 生成 W×H 个像素位置的空间排列
    (将 2D 像素位置映射到 1D 序列,相邻像素在空间上也相邻)
  - 取位移 offset = round((√5 - 1)/2 × N),即黄金比例 × 总像素数
  - 混淆:沿曲线把每个像素位移 offset 个位置
    即 output[curve[j]] = input[curve[j - offset]]  (j = (i + offset) % N)
  - 解混淆:沿曲线反向位移 offset
    即 output[curve[i]] = input[curve[i + offset]]
  - 两者互为完美逆操作(PNG 无损路径下像素级完全还原;
    经过 JPEG 0.95 重压缩仍能保持色彩和主要结构,只是会有少量 JPEG 噪声)
"""

import math
from functools import lru_cache

import numpy as np
import torch

# Save / Preview 节点用到的运行时依赖。
# ComfyUI 内置环境下 folder_paths / PIL / comfy.cli_args 都可用;
# 这里放 try-import 让节点在某些边缘环境(裸 Python -c 单元测试等)不至于
# 因为缺依赖直接崩,而是可以分别提示。
import os
import json
import random

try:
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo  # 注意:PngInfo 不在 PIL 顶层,必须走 PngImagePlugin
    _PIL_OK = True
except Exception:
    Image = None
    PngInfo = None
    _PIL_OK = False

try:
    import folder_paths
    _FOLDER_PATHS_OK = True
except Exception:
    folder_paths = None
    _FOLDER_PATHS_OK = False

try:
    from comfy.cli_args import args
except Exception:
    class _ArgsStub:
        disable_metadata = False
    args = _ArgsStub()


# 黄金比例常量 (√5 - 1) / 2,与原 JS 实现一致
GOLDEN_RATIO = (math.sqrt(5) - 1) / 2


# ============================================================
# Hilbert/Gilbert 2D 曲线生成
# ============================================================

def _sign(v):
    """返回 v 的符号:正 1,负 -1,零 0。"""
    if v > 0:
        return 1
    if v < 0:
        return -1
    return 0


def _generate2d(x, y, ax, ay, bx, by, coords):
    """
    递归生成 Gilbert 2D 曲线的下一个坐标点并追加到 coords。
    直接移植自 https://xfqtphx.netlify.app/ 的 JS 实现。
    """
    w = abs(ax + ay)
    h = abs(bx + by)

    dax = _sign(ax); day = _sign(ay)
    dbx = _sign(bx); dby = _sign(by)

    # trivial 行
    if h == 1:
        for _ in range(w):
            coords.append((x, y))
            x += dax
            y += day
        return

    # trivial 列
    if w == 1:
        for _ in range(h):
            coords.append((x, y))
            x += dbx
            y += dby
        return

    ax2 = ax // 2; ay2 = ay // 2
    bx2 = bx // 2; by2 = by // 2

    w2 = abs(ax2 + ay2)
    h2 = abs(bx2 + by2)

    if 2 * w > 3 * h:
        if (w2 % 2) and (w > 2):
            # prefer even steps
            ax2 += dax
            ay2 += day
        # long case: split in two parts only
        _generate2d(x, y, ax2, ay2, bx, by, coords)
        _generate2d(x + ax2, y + ay2, ax - ax2, ay - ay2, bx, by, coords)
    else:
        if (h2 % 2) and (h > 2):
            # prefer even steps
            bx2 += dbx
            by2 += dby
        # standard case: one step up, one long horizontal, one step down
        _generate2d(x, y, bx2, by2, ax2, ay2, coords)
        _generate2d(x + bx2, y + by2, ax, ay, bx - bx2, by - by2, coords)
        _generate2d(
            x + (ax - dax) + (bx2 - dbx),
            y + (ay - day) + (by2 - dby),
            -bx2, -by2, -(ax - ax2), -(ay - ay2),
            coords,
        )


def gilbert2d(width, height):
    """生成 width×height 矩形上的 Gilbert 2D 曲线坐标序列。

    Returns:
        list of (x, y) tuples,len = width*height。
        列表下标 i 对应的 (x,y) 是曲线"走到的第 i 个"像素位置。
    """
    coords = []
    if width >= height:
        _generate2d(0, 0, width, 0, 0, height, coords)
    else:
        _generate2d(0, 0, 0, height, width, 0, coords)
    return coords


# ============================================================
# 索引映射 + 缓存
# ============================================================

@lru_cache(maxsize=32)
def _curve_index_cached(width, height, offset_factor):
    """缓存 (W, H, offset_factor) 对应的 src/dst 索引数组。

    返回:
        src_flat: 源像素线性索引 (长度 N = W*H)
        dst_flat: 目标像素线性索引 (长度 N)

    直接使用 flat index(每像素 1 个位置)而不是 RGBA 的 ×4,
    因为实际像素数组下采样时按 HWC 整体看,RGB 三通道同步移动。
    """
    N = width * height
    if N == 0:
        empty = np.empty(0, dtype=np.int64)
        return empty, empty

    # 取整 rounded offset,与 JS 的 Math.round 一致
    raw_offset = offset_factor * N
    offset = int(raw_offset + 0.5) if raw_offset >= 0 else int(raw_offset - 0.5)
    offset = offset % N

    coords = gilbert2d(width, height)
    pts = np.asarray(coords, dtype=np.int64).reshape(N, 2)

    i = np.arange(N, dtype=np.int64)
    j = (i + offset) % N

    src_xy = pts[i]
    dst_xy = pts[j]
    src_flat = (src_xy[:, 0] + src_xy[:, 1] * width).astype(np.int64)
    dst_flat = (dst_xy[:, 0] + dst_xy[:, 1] * width).astype(np.int64)
    return src_flat, dst_flat


def _curve_index(width, height, offset_factor=None):
    """对外接口。offset_factor=None 表示使用黄金比例。"""
    if offset_factor is None:
        offset_factor = GOLDEN_RATIO
    return _curve_index_cached(width, height, float(offset_factor))


# ============================================================
# 节点: GilbetImageObfuscate
# ============================================================

class GilbertImageObfuscate:
    """
    图片混淆/解混淆 (基于 Gilbert 2D 空间填充曲线)

    用法:
        - 输入 IMAGE (B,H,W,C) 格式 tensor
        - mode 选 obfuscate (混淆) 或 deobfuscate (解混淆)
        - offset_factor 留空使用黄金比例 0.618...,也可手动指定 [0, 1]
          混淆与解混淆必须使用同一个 offset_factor 才能正确还原
        - 输出与输入同 shape 的 IMAGE tensor
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE", {
                    "tooltip": "待处理的图片张量 BHWC,float32 0..1",
                }),
                "mode": (["obfuscate", "deobfuscate"], {
                    "default": "obfuscate",
                    "tooltip": "混淆 = 给图片加扰动;解混淆 = 还原 (必须用相同 offset_factor)",
                }),
            },
            "optional": {
                "offset_factor": ("FLOAT", {
                    "default": GOLDEN_RATIO,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.0001,
                    "round": 0.0001,
                    "display": "number",
                    "tooltip": (
                        "位移占总像素数的比例。默认 (√5-1)/2 ≈ 0.618 "
                        "(与小番茄图片混淆页面算法一致)。"
                        "0 = 不移动;"
                        "相同的混淆/解混淆调用必须使用相同 offset_factor 才能还原。"
                    ),
                }),
                "verbose": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "打印每次调用的偏移量/WxH/耗时到控制台",
                }),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "process"
    CATEGORY = "image/obfuscate"
    DESCRIPTION = (
        "图片混淆/解混淆 (Gilbert 2D 曲线)。"
        "混淆后图片即使被 JPEG 重压缩仍能保持色彩和主要结构。"
        "PNG 路径下混淆 + 解混淆可字节级还原原始图片。"
    )

    def process(self, image, mode="obfuscate", offset_factor=None, verbose=False):
        """主入口。image 是 ComfyUI 标准的 BHWC float32 tensor。"""
        if offset_factor is None:
            offset_factor = GOLDEN_RATIO

        if verbose:
            import time
            t0 = time.perf_counter()

        # image: (B, H, W, C) torch float32 in [0, 1]
        out = image.clone()
        B, H, W, C = image.shape

        # 一次性计算好这一 (W, H) 的索引映射(整个 batch 复用)
        src_flat, dst_flat = _curve_index(W, H, offset_factor=float(offset_factor))

        # 防止非连续内存写
        src_flat = np.ascontiguousarray(src_flat)
        dst_flat = np.ascontiguousarray(dst_flat)

        for b in range(B):
            # HWC,保持原 dtype (一般是 float32,直接做精确置换,不经 uint8 量化)
            arr = np.ascontiguousarray(image[b].cpu().numpy())
            N = H * W

            # 把像素视作 (N, C) 的行,每行是一个像素的全部通道
            # 这样 src_flat/dst_flat (长度 N 的扁平像素索引) 才能直接用做高级索引
            arr_flat = arr.reshape(N, C)
            perm_flat = np.empty_like(arr_flat)

            if mode == "obfuscate":
                # output[dst_flat] = input[src_flat]  →  像素位置错位
                perm_flat[dst_flat] = arr_flat[src_flat]
            else:  # deobfuscate
                # output[src_flat] = input[dst_flat]  →  与混淆互逆
                perm_flat[src_flat] = arr_flat[dst_flat]

            out[b] = torch.from_numpy(perm_flat.reshape(H, W, C))

        if verbose:
            dt = (time.perf_counter() - t0) * 1000
            offset_used = int(round(float(offset_factor) * W * H)) % (W * H)
            print(
                f"[GilbertImageObfuscate] mode={mode} batch={B} "
                f"size={W}x{H} offset={offset_used} "
                f"({dt:.1f}ms)"
            )

        return (out,)


# ============================================================
# 节点: GilbertImageObfuscateSave
#   - 参考 ComfyUI 内置 SaveImage
#   - 先对 IMAGE 做 Gilbert 2D 混淆/解混淆,再保存到 ComfyUI/output 目录
# ============================================================

class GilbertImageObfuscateSave:
    """混淆/解混淆后保存到 ComfyUI output 目录。

    工作链路:
        IMAGE → (Gilbert 2D 曲线置换) → IMAGE → (PNG 存盘到 output/) → UI 预览

    复用现有的 ``GilbertImageObfuscate.process`` 做像素置换(共享 ``_curve_index``
    的 LRU 缓存,首次生成曲线后再次调用同尺寸图几乎零额外开销)。

    与内置 ``SaveImage`` 的关键差异:
        - ``mode`` 在存盘前先把图像置换/还原
        - ``with_metadata`` 默认 False:混淆后的图不写 prompt 元数据,避免 prompt 泄露
        - 透传的 IMAGE 出口返回的是**已混淆的图**,便于后续节点再串接混淆链路
    """

    OUTPUT_NODE = True

    def __init__(self):
        # 与 ComfyUI 内置 SaveImage 完全一致的存盘行为
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"
        self.prefix_append = ""
        self.compress_level = 4

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE", {
                    "tooltip": "待混淆并保存的图片 BHWC float32 张量",
                }),
                "mode": (["obfuscate", "deobfuscate"], {
                    "default": "obfuscate",
                    "tooltip": "obfuscate = 错位像素；deobfuscate = 还原(须与混淆时同 offset_factor)",
                }),
                "filename_prefix": ("STRING", {
                    "default": "ComfyUI_mosaic",
                    "tooltip": (
                        "保存文件名前缀,支持 %date:yyyy-MM-dd%、%Empty Latent Image.width% 等格式化标记。"
                        "默认带 _mosaic 后缀,便于和未混淆图区分。"
                    ),
                }),
            },
            "optional": {
                "offset_factor": ("FLOAT", {
                    "default": GOLDEN_RATIO,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.0001,
                    "round": 0.0001,
                    "display": "number",
                    "tooltip": (
                        "位移占总像素数的比例。默认黄金比例 ≈0.618。"
                        "混淆与解混淆必须使用相同值才能还原。"
                    ),
                }),
                "with_metadata": ("BOOLEAN", {
                    "default": False,
                    "tooltip": (
                        "True = 把 prompt / extra_pnginfo 写入 PNG 元数据(便于追溯,但 prompt 会暴露)。"
                        "默认 False,因为混淆后的图本来就该看不出原内容,带上 prompt 等于自爆。"
                    ),
                }),
                "verbose": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "打印每次调用的偏移量/WxH/耗时到控制台",
                }),
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "save_obfuscated"
    CATEGORY = "image/obfuscate"
    DESCRIPTION = (
        "把 IMAGE 用 Gilbert 2D 曲线混淆/解混淆后,保存到 ComfyUI/output 目录,"
        "同时在 UI 上预览。混淆与解混淆必须用相同的 offset_factor 才能像素级还原。"
    )

    def save_obfuscated(self, images, mode, filename_prefix="ComfyUI_mosaic",
                        offset_factor=None, with_metadata=False, verbose=False,
                        prompt=None, extra_pnginfo=None):
        # ---- 依赖自检 ----
        if not _FOLDER_PATHS_OK:
            raise RuntimeError(
                "[GilbertImageObfuscateSave] folder_paths 不可用,无法获取 output 目录。"
                "该节点必须在 ComfyUI 环境内运行。"
            )
        if not _PIL_OK:
            raise RuntimeError(
                "[GilbertImageObfuscateSave] PIL (Pillow) 不可用,请先安装 Pillow。"
            )
        if offset_factor is None:
            offset_factor = GOLDEN_RATIO

        # ---- 1. 混淆/解混淆(复用核心节点) ----
        obfuscator = GilbertImageObfuscate()
        (obfuscated,) = obfuscator.process(
            images, mode=mode,
            offset_factor=offset_factor, verbose=verbose,
        )

        # ---- 2. 存盘(模式取自 ComfyUI 内置 SaveImage.save_images) ----
        prefix = filename_prefix + self.prefix_append
        full_output_folder, filename, counter, subfolder, _ = (
            folder_paths.get_save_image_path(
                prefix, self.output_dir,
                int(images[0].shape[1]), int(images[0].shape[0]),
            )
        )

        results = []
        for batch_number, image in enumerate(obfuscated):
            arr = np.clip(255.0 * image.cpu().numpy(), 0, 255).astype(np.uint8)
            img = Image.fromarray(arr)

            metadata = None
            if with_metadata and not args.disable_metadata:
                metadata = PngInfo()
                if prompt is not None:
                    metadata.add_text("prompt", json.dumps(prompt))
                if extra_pnginfo is not None:
                    for x in extra_pnginfo:
                        metadata.add_text(x, json.dumps(extra_pnginfo[x]))

            filename_with_batch_num = filename.replace("%batch_num%", str(batch_number))
            file = f"{filename_with_batch_num}_{counter:05}_.png"
            img.save(
                os.path.join(full_output_folder, file),
                pnginfo=metadata,
                compress_level=self.compress_level,
            )
            results.append({
                "filename": file,
                "subfolder": subfolder,
                "type": self.type,
            })
            counter += 1

        # UI 收到 results 后会在 Output 面板渲染 + 写入磁盘(已被我们写好,UI 不会重复写)
        return {"ui": {"images": results}, "result": (obfuscated,)}


# ============================================================
# 节点: GilbertImageObfuscatePreview
#   - 参考 ComfyUI 内置 PreviewImage
#   - 先做 Gilbert 2D 混淆,再写到 temp 目录仅做 UI 预览
#   - 不污染 ComfyUI/output 目录
# ============================================================

class GilbertImageObfuscatePreview(GilbertImageObfuscateSave):
    """混淆后预览,不写入 ComfyUI/output 目录。

    继承自 :class:`GilbertImageObfuscateSave`,只重写三件事:
        - output_dir 改为 ComfyUI temp 目录(用完即弃,前端显示但不入 output)
        - prefix_append 加 ``_temp_xxxxx`` 后缀(避免和正常 Save 冲突)
        - compress_level = 1(快速写,临时文件不值得压)

    其余混淆逻辑、INPUT_TYPES、UI 渲染机制与父类完全一致。
    """

    SEARCH_ALIASES = [
        "preview mosaic", "preview obfuscate", "preview scrambled",
        "preview 混淆", "混淆预览",
    ]
    DESCRIPTION = (
        "把 IMAGE 用 Gilbert 2D 混淆/解混淆后,在 UI 临时预览面板渲染。"
        "不会写入 ComfyUI/output 目录(与内置 PreviewImage 行为一致)。"
    )

    def __init__(self):
        # 与 ComfyUI 内置 PreviewImage 完全一致的临时预览行为
        self.output_dir = folder_paths.get_temp_directory()
        self.type = "temp"
        self.prefix_append = (
            "_temp_" + ''.join(random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(5))
        )
        self.compress_level = 1

    @classmethod
    def INPUT_TYPES(cls):
        # 去掉 filename_prefix / with_metadata(预览不需要)
        return {
            "required": {
                "images": ("IMAGE", {
                    "tooltip": "待混淆并预览的图片 BHWC float32 张量",
                }),
                "mode": (["obfuscate", "deobfuscate"], {
                    "default": "obfuscate",
                    "tooltip": "obfuscate = 错位像素；deobfuscate = 还原(须同 offset_factor)",
                }),
            },
            "optional": {
                "offset_factor": ("FLOAT", {
                    "default": GOLDEN_RATIO,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.0001,
                    "round": 0.0001,
                    "display": "number",
                    "tooltip": (
                        "位移占总像素数的比例。默认黄金比例 ≈0.618。"
                        "混淆与解混淆必须使用相同值才能还原。"
                    ),
                }),
                "verbose": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "打印每次调用的偏移量/WxH/耗时到控制台",
                }),
            },
            "hidden": {
                "prompt": "PROMPT",
                "extra_pnginfo": "EXTRA_PNGINFO",
            },
        }

    def save_obfuscated(self, images, mode, offset_factor=None, verbose=False,
                        prompt=None, extra_pnginfo=None):
        # 预览节点不再接收 filename_prefix / with_metadata,
        # 这里直接 forward 给父类方法,带上安全的默认值。
        return super().save_obfuscated(
            images, mode,
            filename_prefix="ComfyUI_mosaic_preview",
            offset_factor=offset_factor,
            with_metadata=False,  # 预览永远不写元数据
            verbose=verbose,
            prompt=prompt, extra_pnginfo=extra_pnginfo,
        )


# ============================================================
# 节点注册
# ============================================================

NODE_CLASS_MAPPINGS = {
    "GilbertImageObfuscate": GilbertImageObfuscate,
    "GilbertImageObfuscateSave": GilbertImageObfuscateSave,
    "GilbertImageObfuscatePreview": GilbertImageObfuscatePreview,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "GilbertImageObfuscate": "🌀 图片混淆 (Gilbert 2D)",
    "GilbertImageObfuscateSave": "🌀 混淆并保存 (Gilbert 2D)",
    "GilbertImageObfuscatePreview": "🌀 混淆并预览 (Gilbert 2D)",
}
