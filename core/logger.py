"""日志初始化工具。

该模块统一配置控制台日志、运行日志和错误日志。
所有业务代码都通过统一日志对象输出日志，方便本地调试和流水线报告排查。
"""

import logging
from datetime import datetime

from core.path_util import LOG_DIR


RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
INFO_LOG_FILE = LOG_DIR / f"info_{RUN_ID}.log"
ERROR_LOG_FILE = LOG_DIR / f"error_{RUN_ID}.log"


def get_logger(name: str = "api-test") -> logging.Logger:
    """创建或获取项目日志对象。

    日志输出位置：
    - 控制台：实时查看运行过程。
    - `logs/info_运行时间.log`：记录普通运行日志。
    - `logs/error_运行时间.log`：记录错误日志。
    """
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # 标准库日志模块对同名日志对象会返回同一个实例。
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        # 避免 pytest 多次导入模块时重复添加处理器，导致日志重复打印。
        return logger

    # 统一日志格式：时间、级别、文件名、行号、信息。
    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(filename)s:%(lineno)d - %(message)s"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(fmt)

    info_handler = logging.FileHandler(INFO_LOG_FILE, mode="a", encoding="utf-8")
    info_handler.setLevel(logging.INFO)
    info_handler.setFormatter(fmt)

    error_handler = logging.FileHandler(ERROR_LOG_FILE, mode="a", encoding="utf-8")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(fmt)

    # 一个日志对象同时挂三个处理器，实现控制台、本次运行 info 日志、本次运行 error 日志三路输出。
    logger.addHandler(console_handler)
    logger.addHandler(info_handler)
    logger.addHandler(error_handler)
    return logger


logger = get_logger()
