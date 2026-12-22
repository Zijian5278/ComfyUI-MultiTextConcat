"""
Multi Text Concat - 可切换文本拼接节点

提供多个文本输入槽，每个槽可独立启用/禁用，
最终将所有启用的文本按指定拼接符号（默认换行）合并。
"""


class MultiTextConcat:
    """多文本可切换拼接节点"""

    # 文本槽数量 - 改成 16 就是 16 槽
    NUM_SLOTS = 8

    @classmethod
    def INPUT_TYPES(cls):
        inputs = {
            "required": {
                "separator": ("STRING", {
                    "default": "\\n",
                    "multiline": False,
                    "tooltip": "拼接符号。支持 \\n 换行、\\t 制表符、\\\\ 反斜杠、\\, 等转义。留空使用默认换行符。",
                }),
            }
        }
        for i in range(1, cls.NUM_SLOTS + 1):
            inputs["required"][f"⬇ {i}"] = ("BOOLEAN", {
                "default": False,
                "label": f"启用 文本 {i}",
                "tooltip": f"勾选后，文本 {i} 会参与拼接",
            })
            inputs["required"][f"text_{i}"] = ("STRING", {
                "default": "",
                "multiline": True,
                "tooltip": f"文本槽 {i}（留空或开关关闭将被忽略）",
            })
        return inputs

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("text",)
    FUNCTION = "concat"
    CATEGORY = "text/utils"
    DESCRIPTION = (
        "多文本拼接节点：提供 8 个可独立开关的文本输入槽，"
        "按指定拼接符号（默认换行符 \\n）合并所有启用的文本。"
        "支持转义符号 \\n \\t \\\\ 等。"
    )

    def concat(self, separator, **kwargs):
        # 处理拼接符号：支持 \n \t 等转义；空则默认换行
        if not separator:
            sep = "\n"
        else:
            try:
                sep = separator.encode("utf-8").decode("unicode_escape")
            except Exception:
                sep = separator

        # 按顺序收集启用的文本
        parts = []
        for i in range(1, self.NUM_SLOTS + 1):
            enabled = kwargs.get(f"⬇ {i}", False)
            text = kwargs.get(f"text_{i}", "")
            if enabled and text:
                parts.append(text)

        return (sep.join(parts),)


NODE_CLASS_MAPPINGS = {
    "MultiTextConcat": MultiTextConcat,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MultiTextConcat": "Multi Text Concat (可切换文本拼接)",
}