"""项目统一执行入口。

该文件用于在本地或流水线中统一启动 pytest，并根据参数生成 HTML 或 Allure 报告。
执行示例：
- `python3 run.py --env test --mark smoke --report html --real-api`
- `python3 run.py --report none`
"""

import argparse
import os
import sys
from datetime import datetime

import pytest

from core.path_util import REPORT_DIR
from core.read_yaml import load_config
from core.token_util import TokenManager


def build_pytest_args(args: argparse.Namespace) -> list[str]:
    """根据命令行参数拼装 pytest 参数。"""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    # 所有执行都显式传入 --env，保证配置环境可追踪。
    pytest_args = ["--env", args.env]

    if args.real_api:
        pytest_args.append("--real-api")

    mark = args.mark
    if args.case_id and not mark:
        # 指定 case_id 时默认只跑全接口数据驱动用例，避免顺带执行其他测试文件。
        mark = "all_api"

    if mark:
        pytest_args.extend(["-m", mark])

    if args.include_risky:
        pytest_args.append("--include-risky")

    if args.case_id:
        pytest_args.extend(["--case-id", args.case_id])

    if args.repeat > 1:
        pytest_args.extend(["--repeat", str(args.repeat)])

    if args.report == "html":
        # pytest-html 输出单文件报告，适合本地快速查看。
        report_file = REPORT_DIR / f"pytest_report_{datetime.now():%Y%m%d_%H%M%S}.html"
        pytest_args.extend(["--html", str(report_file), "--self-contained-html"])
    elif args.report == "allure":
        # Allure 输出结果目录，后续可用 Allure 命令或流水线插件展示。
        allure_dir = REPORT_DIR / "allure-results"
        pytest_args.extend(["--alluredir", str(allure_dir), "--clean-alluredir"])

    return pytest_args


def mask_value(value: str, left: int = 4, right: int = 4) -> str:
    """脱敏显示配置值。"""
    if not value:
        return "未配置"
    if len(value) <= left + right:
        return "***"
    return f"{value[:left]}***{value[-right:]}"


def check_config(env: str) -> int:
    """检查真实接口运行所需配置。

    返回值：
    - 0：配置满足至少一种运行方式。
    - 1：缺少必要配置。
    """
    config = load_config(env)
    token = config["auth"].get("token", "")
    token_manager = TokenManager(initial_token=token)

    has_token = bool(token)
    token_expired = token_manager.is_expired() if has_token else False
    has_udid = bool(config["device"].get("udid"))
    has_hmac = bool(config["security"].get("hmac_secret"))
    has_aes = bool(config["security"].get("aes_secret"))

    print("配置检查结果")
    print(f"- 环境: {config['env']}")
    print(f"- 基础地址: {config['base_url']}")
    print(f"- udid: {mask_value(config['device'].get('udid', ''))}")
    print(f"- 客户端版本: {config['device'].get('version', '')}")
    print(f"- 已有 JWT: {'已配置' if has_token else '未配置'}")
    if has_token:
        print(f"- JWT 是否过期: {'是' if token_expired else '否'}")
    print(f"- HMAC 密钥: {'已配置' if has_hmac else '未配置'}")
    print(f"- AES 密钥: {'已配置' if has_aes else '未配置'}")

    # 方式一：已有未过期 JWT、设备号、HMAC secret，可直接运行签名接口。
    can_run_with_token = has_token and not token_expired and has_udid and has_hmac

    # 方式二：设备号、HMAC secret、AES secret，可通过 device_verify API 自动获取 JWT。
    can_run_with_device_verify = has_udid and has_hmac and has_aes

    if can_run_with_token:
        print("结论: 可以使用已有 JWT 直接运行真实接口。")
        return 0

    if can_run_with_device_verify:
        print("结论: 可以通过 device_verify 自动获取 JWT 后运行真实接口。")
        return 0

    print("结论: 配置还不完整，真实接口用例会跳过。")
    print("至少满足以下任一方式：")
    print("1. auth.token + device.udid + security.hmac_secret")
    print("2. device.udid + security.hmac_secret + security.aes_secret")
    print("请直接在 config/config.yaml 中填写这些配置。")
    return 1


def main() -> int:
    """解析命令行参数并启动 pytest。"""
    parser = argparse.ArgumentParser(description="suno_music_api_auto 统一执行入口")
    parser.add_argument("--env", default="test", choices=["test", "pre", "prod"], help="运行环境")
    parser.add_argument("--mark", default="", help="用例标记，例如 smoke/regression/music")
    parser.add_argument("--report", default="html", choices=["html", "allure", "none"], help="报告类型")
    parser.add_argument("--real-api", action="store_true", help="发送真实后端请求")
    parser.add_argument("--check-config", action="store_true", help="只检查运行配置，不执行用例")
    parser.add_argument(
        "--include-risky",
        action="store_true",
        help="兼容旧命令，当前风险接口默认执行",
    )
    parser.add_argument(
        "--case-id",
        default="",
        help="只执行 data/all_api_cases.yaml 中指定 case_id 的接口用例",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=1,
        help="重复执行支持 repeat_index 的接口用例次数，适合单接口重复请求",
    )
    args = parser.parse_args()

    os.environ["TEST_ENV"] = args.env
    if args.check_config:
        return check_config(args.env)

    return pytest.main(build_pytest_args(args))


if __name__ == "__main__":
    sys.exit(main())
