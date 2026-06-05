"""项目路径常量。

该模块统一计算项目根目录及常用子目录，避免在代码中散落硬编码路径。
"""

from pathlib import Path


# 当前文件位于 `core/path_util.py`，parents[1] 即项目根目录。
ROOT_DIR = Path(__file__).resolve().parents[1]

# 配置、数据、日志、报告目录统一由这里暴露给其他模块使用。
CONFIG_DIR = ROOT_DIR / "config"
DATA_DIR = ROOT_DIR / "data"
LOG_DIR = ROOT_DIR / "logs"
REPORT_DIR = ROOT_DIR / "reports"
