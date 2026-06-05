"""pytest 公共配置和 fixture。

该文件负责组织测试运行所需的 fixture：
- 命令行参数。
- 环境配置。
- token 管理器。
- 常用业务 API 对象。

测试用例中只需要声明 fixture 名称即可获取对应 API 对象。
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import pytest

from api.asset_api import AssetAPI
from api.content_api import ContentAPI
from api.device_api import DeviceAPI
from api.feedback_api import FeedbackAPI
from api.login_api import LoginAPI
from api.music_api import MusicAPI
from api.notification_api import NotificationAPI
from api.promo_api import PromoAPI
from api.recharge_api import RechargeAPI
from api.resource_api import ResourceAPI
from api.setting_api import SettingAPI
from api.share_api import ShareAPI
from api.suno_api import SunoAPI
from api.upload_api import UploadAPI
from api.user_api import UserAPI
from core.read_yaml import load_config
from core.report_context import get_api_calls, reset_api_calls
from core.token_util import TokenManager


MODULE_MARKER_MAP = {
    "login": "登录",
    "music": "音乐",
    "user": "用户",
    "recharge": "充值",
    "setting": "配置",
    "content": "内容",
    "resource": "资源",
    "device": "设备",
    "asset": "静态资源",
    "feedback": "反馈",
    "notification": "通知",
    "promo": "优惠",
    "share": "分享",
    "suno": "Suno",
    "upload": "上传",
    "all_api": "全接口",
    "smoke": "冒烟",
    "regression": "回归",
}

MODULE_FILE_MAP = {
    "test_login": "登录",
    "test_music": "音乐",
    "test_user": "用户",
    "test_recharge": "充值",
    "test_setting": "配置",
    "test_content": "内容",
    "test_resource_flow": "资源",
    "test_framework": "框架自检",
    "test_all_api_cases": "全接口",
}


@pytest.hookimpl(trylast=True)
def pytest_configure(config: pytest.Config) -> None:
    """清空 pytest-html 默认环境信息。

    Environment 明细统一放到 docs/环境和技术栈.md，HTML 报告里不展示。
    """
    try:
        from pytest_metadata.plugin import metadata_key
    except ImportError:
        return

    config.stash[metadata_key].clear()


def pytest_runtest_setup(item: pytest.Item) -> None:
    """每条用例开始前清空接口调用摘要。"""
    reset_api_calls()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]):
    """把用例模块、接口状态和 response msg 挂到 pytest report 对象上。"""
    outcome = yield
    report = outcome.get_result()

    # pytest-html 的表格 hook 只能拿到 report，所以这里先写入自定义属性。
    api_calls = get_api_calls()
    report.business_module = _get_business_module(item)
    report.api_status = _format_api_status(api_calls)
    report.response_msg_or_skip_reason = _format_response_msg_or_skip_reason(
        report,
        api_calls,
    )


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """根据 --repeat 参数为支持 repeat_index 的用例生成重复执行次数。"""
    if "repeat_index" not in metafunc.fixturenames:
        return

    repeat_count = max(1, int(metafunc.config.getoption("--repeat")))
    metafunc.parametrize(
        "repeat_index",
        range(1, repeat_count + 1),
        ids=lambda value: f"repeat_{value}",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """按 --case-id 过滤全接口数据驱动用例。"""
    selected_case_id = config.getoption("--case-id")
    if not selected_case_id:
        return

    selected_items = []
    deselected_items = []
    for item in items:
        case = getattr(getattr(item, "callspec", None), "params", {}).get("case")
        if not case:
            selected_items.append(item)
            continue

        if case.get("case_id") == selected_case_id:
            selected_items.append(item)
        else:
            deselected_items.append(item)

    if deselected_items:
        config.hook.pytest_deselected(items=deselected_items)
        items[:] = selected_items


def pytest_html_report_title(report) -> None:
    """固定 pytest-html 报告标题。"""
    report.title = "接口自动化测试报告"


def pytest_html_results_table_header(cells: list[str]) -> None:
    """将 pytest-html 结果表头改成中文，并增加接口测试常用定位列。"""
    cells[:] = [
        '<th class="sortable" data-column-type="result">结果</th>',
        "<th>模块</th>",
        '<th class="sortable" data-column-type="testId">用例</th>',
        "<th>接口状态</th>",
        "<th>响应 msg / 跳过原因</th>",
        '<th class="sortable" data-column-type="duration">耗时</th>',
        "<th>附件</th>",
    ]


def pytest_html_results_table_row(report, cells: list[str]) -> None:
    """将结果表格行补充成中文展示。

    说明：
    - report.result 仍保留 pytest-html 原始英文状态，保证筛选逻辑不受影响。
    - 结果列通过前端脚本展示为中文，避免影响 pytest-html 内部数据。
    """
    if not cells:
        return

    cells.insert(1, f'<td class="col-module">{report.business_module}</td>')
    cells.insert(3, f'<td class="col-api-status">{report.api_status}</td>')
    cells.insert(
        4,
        f'<td class="col-response-msg">{report.response_msg_or_skip_reason}</td>',
    )


def pytest_html_results_summary(prefix, summary, postfix, session) -> None:
    """优化 pytest-html 报告展示文案。

    说明：
    - Environment 区块只反映本机运行环境，报告中隐藏，统一写入 docs。
    - 请求和响应原始数据保留在 logs/info_*.log，报告只提供定位说明。
    """
    prefix.extend(
        [
            """
            <style>
              #environment-header, #environment {
                display: none !important;
              }
              .report-note {
                margin: 8px 0 12px;
                padding: 8px 10px;
                border-left: 4px solid #2f80ed;
                background: #f5f9ff;
                color: #1f2937;
                font-size: 13px;
              }
              #results-table .col-module {
                min-width: 64px;
                white-space: nowrap;
              }
              #results-table .col-api-status {
                min-width: 260px;
                max-width: 460px;
                word-break: break-word;
              }
              #results-table .col-response-msg {
                min-width: 160px;
                max-width: 360px;
                white-space: normal;
                word-break: break-word;
              }
              #results-table .api-call {
                line-height: 1.45;
                margin: 1px 0;
              }
              #results-table .api-ok {
                color: #008000;
                font-weight: 600;
              }
              #results-table .api-warn {
                color: #d97706;
                font-weight: 600;
              }
              #results-table .api-error {
                color: #dc2626;
                font-weight: 600;
              }
              #results-table .api-cost {
                color: #6b7280;
                margin-left: 4px;
              }
            </style>
            """,
            """
            <script>
              document.addEventListener("DOMContentLoaded", function () {
                const title = document.getElementById("title");
                if (title) title.textContent = "接口自动化测试报告";

                const generated = document.querySelector("body > p");
                if (generated) {
                  generated.innerHTML = generated.innerHTML
                    .replace("Report generated on", "报告生成时间：")
                    .replace(" at ", " ")
                    .replace(" by ", "，生成工具：");
                }

                const summaryTitle = document.querySelector(".summary h2");
                if (summaryTitle) summaryTitle.textContent = "执行汇总";

                const runCount = document.querySelector(".run-count");
                if (runCount) {
                  const text = runCount.textContent.trim();
                  const match = text.match(/(\\d+) tests? took (.+)\\./);
                  if (match) runCount.textContent = `本次执行 ${match[1]} 条用例，耗时 ${match[2]}。`;
                }

                const filterTip = document.querySelector("p.filter");
                if (filterTip) filterTip.textContent = "勾选或取消勾选状态，可以筛选结果。";

                const showAll = document.getElementById("show_all_details");
                if (showAll) showAll.textContent = "展开全部详情";

                const hideAll = document.getElementById("hide_all_details");
                if (hideAll) hideAll.textContent = "收起全部详情";

                const resultMap = {
                  "Failed": "失败",
                  "Passed": "通过",
                  "Skipped": "跳过",
                  "Expected failures": "预期失败",
                  "Unexpected passes": "非预期通过",
                  "Errors": "错误",
                  "Reruns": "重跑",
                  "Retried": "已重试"
                };
                const translateResults = function (root) {
                  if (!root || !root.querySelectorAll) return;
                  root.querySelectorAll(".col-result").forEach(function (cell) {
                    Object.entries(resultMap).forEach(function ([english, chinese]) {
                      cell.textContent = cell.textContent.replace(english, chinese);
                    });
                  });
                };

                const noResult = document.querySelector("#template_results-table__body--empty td");
                if (noResult) noResult.textContent = "未找到结果，请检查筛选条件。";

                document.querySelectorAll(".filters span").forEach(function (span) {
                  Object.entries(resultMap).forEach(function ([english, chinese]) {
                    span.textContent = span.textContent.replace(english, chinese);
                  });
                });

                translateResults(document);

                const observer = new MutationObserver(function (mutations) {
                  mutations.forEach(function (mutation) {
                    if (mutation.target) translateResults(mutation.target);
                  });
                });
                observer.observe(document.body, { childList: true, subtree: true });

                document.querySelectorAll(".log").forEach(function (log) {
                  log.textContent = log.textContent.replace("No log output captured.", "未捕获到日志输出。");
                });
              });
            </script>
            """,
            """
            <div class="report-note">
              表格展示每条用例的模块、接口状态、response msg、跳过原因和耗时。
              完整请求 URL、headers、请求参数、HTTP 状态码和 response body 已记录到
              <code>logs/info_*.log</code>；异常和错误记录到 <code>logs/error_*.log</code>。
            </div>
            """,
        ]
    )


def _get_business_module(item: pytest.Item) -> str:
    """根据 marker 或测试文件名识别业务模块。"""
    for marker in item.iter_markers():
        module_name = MODULE_MARKER_MAP.get(marker.name)
        if module_name and marker.name not in {"smoke", "regression"}:
            return module_name

    file_stem = Path(str(item.fspath)).stem
    return MODULE_FILE_MAP.get(file_stem, file_stem.replace("test_", ""))


def _format_api_status(api_calls: list[dict[str, Any]]) -> str:
    """将 API 调用摘要格式化为 pytest-html 表格单元格。"""
    if not api_calls:
        return "-"

    lines = []
    for call in api_calls:
        method = html.escape(str(call.get("method", "")))
        path = html.escape(str(call.get("path", "")))
        status = html.escape(str(call.get("status", "")))
        cost = _format_api_cost(call.get("elapsed_ms"))
        status_class = _get_api_status_class(status)
        lines.append(
            '<div class="api-call">'
            f'<span class="{status_class}">{method} {path} -> {status}</span>'
            f"{cost}"
            "</div>"
        )
    return "".join(lines)


def _format_api_cost(elapsed_ms: Any) -> str:
    """格式化单接口请求耗时。"""
    if elapsed_ms is None:
        return ""
    try:
        return f'<span class="api-cost">{float(elapsed_ms):.0f}ms</span>'
    except (TypeError, ValueError):
        return ""


def _get_api_status_class(status: str) -> str:
    """根据 HTTP 状态码返回报告展示样式。"""
    if not status.isdigit():
        return "api-error"

    status_code = int(status)
    if 200 <= status_code < 400:
        return "api-ok"
    if 400 <= status_code < 500:
        return "api-warn"
    return "api-error"


def _format_response_msg_or_skip_reason(
    report: pytest.TestReport,
    api_calls: list[dict[str, Any]],
) -> str:
    """展示 response msg；跳过用例展示跳过原因。"""
    if report.skipped and isinstance(report.longrepr, tuple):
        reason = str(report.longrepr[2])
        return html.escape(_compact_text(reason, max_length=180))

    messages = []
    for call in api_calls:
        response_msg = call.get("response_msg", "")
        error = call.get("error", "")
        message = response_msg or error
        if not message:
            continue

        messages.append(
            '<div class="api-call">'
            f"msg：{html.escape(_compact_text(str(message), 120))}"
            "</div>"
        )

    if messages:
        return "".join(messages)

    if report.failed:
        reason = getattr(report, "longreprtext", "") or str(report.longrepr)
        return html.escape(_compact_text(reason, max_length=180))

    return "-"


def _compact_text(text: str, max_length: int) -> str:
    """压缩多行文本，控制表格单元格长度。"""
    compacted = " ".join(str(text).split())
    if len(compacted) <= max_length:
        return compacted
    return compacted[:max_length] + "..."


def pytest_addoption(parser: pytest.Parser) -> None:
    """注册项目自定义命令行参数。"""
    parser.addoption("--env", action="store", default=None, help="运行环境：test/pre/prod")
    parser.addoption(
        "--real-api",
        action="store_true",
        default=False,
        help="发送真实后端请求",
    )
    parser.addoption(
        "--include-risky",
        action="store_true",
        default=False,
        help="兼容旧命令，当前风险接口默认执行",
    )
    parser.addoption(
        "--case-id",
        action="store",
        default="",
        help="只执行 data/all_api_cases.yaml 中指定 case_id 的用例",
    )
    parser.addoption(
        "--repeat",
        action="store",
        default="1",
        help="支持 repeat_index 的用例重复执行次数",
    )


@pytest.fixture(scope="session")
def config(pytestconfig: pytest.Config) -> dict:
    """读取当前测试环境配置。"""
    return load_config(pytestconfig.getoption("--env"))


@pytest.fixture(scope="session")
def require_real_api(pytestconfig: pytest.Config, config: dict) -> None:
    """控制真实接口请求开关。

    默认跳过真实请求，避免本地未配置密钥时误调用后端。
    """
    if not pytestconfig.getoption("--real-api"):
        pytest.skip("真实接口执行未开启，需要添加 --real-api 参数后才会运行。")

    if config["auth"].get("mode") == "device_verify":
        token = config["auth"].get("token", "")
        has_existing_token = bool(token)
        missing = []

        # 所有签名 API 都需要设备号和 HMAC secret。
        if not config["device"].get("udid"):
            missing.append("udid")
        if not config["security"].get("hmac_secret"):
            missing.append("hmac_secret")

        # 没有现成 JWT 时，需要 AES secret 调用 device_verify API 获取 JWT。
        if not has_existing_token and not config["security"].get("aes_secret"):
            missing.append("aes_secret")

        if missing:
            pytest.skip(f"设备校验认证缺少必要配置：{missing}")


@pytest.fixture(scope="session")
def token_manager(config: dict, require_real_api: None) -> TokenManager:
    """初始化 session 共用的 token 管理器。"""
    manager = TokenManager(initial_token=config["auth"].get("token", ""))
    device_api = DeviceAPI(config=config, token_manager=manager)

    # 只有设备校验配置完整时，才允许 token 过期后自动刷新。
    can_refresh = all(
        [
            config["device"].get("udid"),
            config["security"].get("hmac_secret"),
            config["security"].get("aes_secret"),
        ]
    )
    if can_refresh:
        manager.set_refresh_func(device_api.get_authorization)
    return manager


@pytest.fixture()
def login_api(config: dict) -> LoginAPI:
    """提供登录 API 对象。"""
    return LoginAPI(config=config)


@pytest.fixture()
def music_api(config: dict, token_manager: TokenManager) -> MusicAPI:
    """提供音乐 API 对象。"""
    return MusicAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def user_api(config: dict, token_manager: TokenManager) -> UserAPI:
    """提供用户 API 对象。"""
    return UserAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def resource_api(config: dict, token_manager: TokenManager) -> ResourceAPI:
    """提供通用资源 API 模板对象。"""
    return ResourceAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def device_api(config: dict, token_manager: TokenManager) -> DeviceAPI:
    """提供设备 API 对象。"""
    return DeviceAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def content_api(config: dict, token_manager: TokenManager) -> ContentAPI:
    """提供内容 API 对象。"""
    return ContentAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def setting_api(config: dict, token_manager: TokenManager) -> SettingAPI:
    """提供设置 API 对象。"""
    return SettingAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def recharge_api(config: dict, token_manager: TokenManager) -> RechargeAPI:
    """提供充值 API 对象。"""
    return RechargeAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def asset_api(config: dict, token_manager: TokenManager) -> AssetAPI:
    """提供静态资源 API 对象。"""
    return AssetAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def feedback_api(config: dict, token_manager: TokenManager) -> FeedbackAPI:
    """提供反馈 API 对象。"""
    return FeedbackAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def notification_api(config: dict, token_manager: TokenManager) -> NotificationAPI:
    """提供通知 API 对象。"""
    return NotificationAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def promo_api(config: dict, token_manager: TokenManager) -> PromoAPI:
    """提供优惠 API 对象。"""
    return PromoAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def share_api(config: dict, token_manager: TokenManager) -> ShareAPI:
    """提供分享 API 对象。"""
    return ShareAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def suno_api(config: dict, token_manager: TokenManager) -> SunoAPI:
    """提供 Suno 透传 API 对象。"""
    return SunoAPI(config=config, token_manager=token_manager)


@pytest.fixture()
def upload_api(config: dict, token_manager: TokenManager) -> UploadAPI:
    """提供上传 API 对象。"""
    return UploadAPI(config=config, token_manager=token_manager)
