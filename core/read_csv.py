"""CSV 测试数据读取工具。

简单表格型测试数据推荐使用 CSV，例如登录用例、枚举参数用例。
读取结果统一返回 `list[dict]`，便于 pytest 参数化。
"""

import csv
from pathlib import Path


def read_csv(file_path: str | Path) -> list[dict[str, str]]:
    """读取 CSV 文件并返回字典列表。"""
    # utf-8-sig 可以兼容 Excel 保存 CSV 时自动带 BOM 的情况。
    with Path(file_path).open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))
