# suno_music_api_auto

`suno_music_api_auto` 是一个基于 Python、pytest、requests 的接口自动化测试项目，面向 Suno Music 后端接口的长期维护、数据驱动测试、自动化报告和 CI/CD 集成场景。

项目采用企业常见的分层结构，将接口请求、业务封装、测试用例、测试数据、配置、日志和执行入口拆分管理。测试用例层不直接调用 `requests`，所有 HTTP 请求统一通过 `BaseAPI` 发出，便于统一处理 token、签名、日志、超时、异常和响应解析。

本项目优先保持简单：少量核心目录、少量公共工具、少量示例用例。复杂能力先记录在 `docs/`，确认需要后再落地。

## 1. 项目定位

本项目用于承接 `suno_music` 目录下原有的零散 requests 请求脚本，并逐步演进为可维护、可扩展、可接入 Jenkins 或其他 CI/CD 平台的接口自动化测试框架。

核心目标：

1. 统一请求封装，减少重复代码。
2. 统一配置管理，支持测试、预发、生产环境切换。
3. 统一 token 管理，避免每个用例重复登录。
4. 统一日志记录，便于定位接口失败原因。
5. 测试数据和测试逻辑分离，支持 CSV/YAML 参数化。
6. 支持 pytest marker 分组执行 smoke、regression、login、user、music 等用例。
7. 支持 pytest-html 和 Allure 测试报告。
8. 支持 Jenkins 定时任务、提交触发和报告归档。

## 2. 技术栈

```text
Python
pytest
requests
PyYAML
pytest-html
allure-pytest
cryptography
logging
```

其中：

1. `pytest` 负责用例组织、fixture、参数化和 marker 分组。
2. `requests` 负责 HTTP 请求。
3. `PyYAML` 负责读取配置和 YAML 测试数据。
4. `pytest-html` 适合生成轻量级单文件 HTML 报告。
5. `allure-pytest` 适合在 Jenkins 中生成更完整的可视化测试报告。
6. `cryptography` 用于 Suno 接口中的 AES 加解密。
7. `logging` 用于运行日志和错误日志记录。

## 3. 目录结构

```text
suno_music_api_auto/
├── api/
│   ├── base_api.py          # 基础请求封装
│   ├── asset_api.py         # 静态资源接口封装
│   ├── content_api.py       # 热门数据、灵感、场景主题接口封装
│   ├── device_api.py        # 设备校验、JWT 获取
│   ├── feedback_api.py      # 意见反馈接口封装
│   ├── login_api.py         # 通用账号密码登录接口示例
│   ├── music_api.py         # 音乐相关接口封装
│   ├── notification_api.py  # 消息通知接口封装
│   ├── promo_api.py         # 优惠码接口封装
│   ├── recharge_api.py      # 充值和支付接口封装
│   ├── resource_api.py      # 通用 CRUD 链路模板
│   ├── setting_api.py       # 设置接口封装
│   ├── share_api.py         # 分享接口封装
│   ├── suno_api.py          # Suno submit/fetch 接口封装
│   ├── upload_api.py        # 上传接口封装
│   └── user_api.py          # 用户相关接口封装
├── config/
│   └── config.yaml          # 环境、账号、设备、密钥等配置
├── core/
│   ├── assert_util.py       # 公共断言方法
│   ├── logger.py            # 日志配置
│   ├── path_util.py         # 项目路径常量
│   ├── read_csv.py          # CSV 读取工具
│   ├── read_yaml.py         # YAML 读取，保留环境变量占位符兼容
│   ├── signature_util.py    # Client-Signature、AES 加解密
│   └── token_util.py        # token 缓存、过期判断、刷新
├── data/
│   ├── all_api_cases.yaml
│   ├── content_cases.yaml
│   ├── login_cases.csv
│   ├── music_generate_cases.yaml
│   └── resource_cases.yaml
├── docs/
│   ├── 接口迁移清单.md     # 原散脚本到 api 层的迁移清单
│   ├── 新增一个接口测试用例详细举例.md
│   ├── 配置说明.md         # 真实接口运行配置说明
│   ├── 常用命令.md         # 本项目高频命令汇总
│   ├── 环境和技术栈.md     # 运行环境、技术栈和报告展示约定
│   ├── 交付清单.md         # 当前交付内容和验收说明
│   ├── 后续扩展研究.md     # 后续扩展研究文档
│   ├── 全接口用例与重复执行说明.md
│   └── 问题及注意事项/
│       └── 接口自动化和UI自动化启动方式差异.md
├── logs/
│   ├── info_*.log           # 每次运行自动生成
│   └── error_*.log          # 每次运行自动生成
├── reports/
├── tests/
│   ├── test_all_api_cases.py
│   ├── test_content.py
│   ├── test_framework.py
│   ├── test_login.py
│   ├── test_music.py
│   ├── test_recharge.py
│   ├── test_resource_flow.py
│   ├── test_setting.py
│   └── test_user.py
├── conftest.py              # 公共 fixture
├── pytest.ini               # pytest 配置
├── requirements.txt         # 项目依赖
└── run.py                   # 统一执行入口
```

分层说明：

1. `api/` 负责接口业务封装，每个业务模块一个 API 类。
2. `core/` 负责公共基础能力，不写具体业务接口。
3. `tests/` 负责 pytest 测试用例和断言。
4. `data/` 负责测试数据，用例通过参数化读取数据。
5. `config/` 负责环境配置、账号配置、设备配置和密钥引用。
6. `logs/` 负责保存运行日志和错误日志。
7. `reports/` 负责保存测试报告。
8. `conftest.py` 负责管理公共 fixture，例如 config、token_manager、API 对象。
9. `run.py` 负责提供统一命令行入口。

接口迁移明细见 `docs/接口迁移清单.md`。

真实接口运行配置见 `docs/配置说明.md`。

本项目高频命令见 `docs/常用命令.md`。

全接口用例和单接口重复执行说明见 `docs/全接口用例与重复执行说明.md`。

新增接口测试用例的完整示例见 `docs/新增一个接口测试用例详细举例.md`。

运行环境、技术栈和报告展示约定见 `docs/环境和技术栈.md`。

当前交付内容见 `docs/交付清单.md`。

暂不落地的 CI/CD、报告增强、覆盖率平台化等方向见 `docs/后续扩展研究.md`。

常见问题和注意事项记录在 `docs/问题及注意事项/`。

## 4. 环境安装

进入项目目录：

```bash
cd /Users/a123/PycharmProjects/Virtualenv_project/yueling_project/tests/api_auto/suno_music_api_auto
```

创建并激活虚拟环境：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

## 5. 依赖说明

`requirements.txt` 示例：

```text
pytest>=8.0.0
requests>=2.31.0
PyYAML>=6.0.0
pytest-html>=4.1.0
allure-pytest>=2.13.0
cryptography>=42.0.0
```

`cryptography` 只在执行 AES 加解密接口时需要。项目收集用例阶段不会强制导入该依赖，但真实请求前应完整安装依赖。

## 6. 配置管理

配置文件：`config/config.yaml`

示例：

```yaml
default_env: test

envs:
  test:
    base_url: "http://fanzhou.hotshd.com:8080"
    timeout: 15
    verify_ssl: false
    default_headers:
      X-Env-Flags: "gray"

  pre:
    base_url: "https://pre.example.com"
    timeout: 15
    verify_ssl: true
    default_headers: {}

  prod:
    base_url: "https://api.example.com"
    timeout: 15
    verify_ssl: true
    default_headers: {}
```

支持通过命令行切换环境：

```bash
python3 run.py --env test
python3 run.py --env pre
python3 run.py --env prod
```

当前项目默认直接修改 `config/config.yaml`。

完整配置方式见：

```text
docs/配置说明.md
```

运行前检查配置：

```bash
python3 run.py --env test --check-config
```

`read_yaml.py` 仍兼容 `${VAR:default}` 写法，但日常使用不要求配置环境变量。

## 7. 日志模块

日志入口：`core/logger.py`

日志输出：

```text
logs/info_运行时间.log
logs/error_运行时间.log
控制台输出
```

说明：

```text
日志按运行时间生成独立文件，不会因为下一次运行而覆盖上一轮日志。
```

日志格式：

```text
时间 [日志级别] 文件名:行号 - 日志信息
```

示例：

```text
2026-05-25 10:00:00 [INFO] base_api.py:140 - REQ POST http://...
2026-05-25 10:00:01 [ERROR] base_api.py:167 - HTTP request failed: ...
```

`BaseAPI` 会统一记录请求 URL、headers、请求参数、响应状态码和完整响应内容。当前日志按原始数据记录，不做脱敏。

## 8. BaseAPI 请求封装

基础封装文件：`api/base_api.py`

能力范围：

1. 封装 `GET`、`POST`、`PUT`、`DELETE`。
2. 支持 `headers`、`params`、`json`、`data`、`files`。
3. 支持统一 `timeout`。
4. 支持请求和响应日志。
5. 支持 `requests.RequestException` 异常捕获和错误日志。
6. 支持自动添加 `Authorization`。
7. 支持 Suno `Client-Signature`。
8. 支持 401 时自动刷新 token 并重试一次。

业务 API 中的典型调用：

```python
response = self.post(
    "/api/music/generate",
    json=payload,
    headers={"Content-Type": "application/json"},
    need_auth=True,
    need_sign=True,
)
```

## 9. token 管理

token 管理文件：`core/token_util.py`

主要能力：

1. 保存 token。
2. 判断 JWT 是否即将过期。
3. token 为空或过期时调用刷新函数重新获取。
4. 接口返回 401 时，`BaseAPI` 自动刷新 token 并重试一次。

Suno 当前使用设备校验方式获取 JWT，相关逻辑在 `api/device_api.py`：

```python
result = device_api.verify_device()
token = result["data"]["authorization"]
```

公共 fixture 在 `conftest.py` 中初始化 `TokenManager`，业务用例无需重复登录。

## 10. 接口业务层

接口业务层位于 `api/` 目录。

示例：`api/music_api.py`

```python
class MusicAPI(BaseAPI):
    def generate_music(self, prompt, vocal_gender="male", model="chirp-v3-5"):
        payload = {
            "prompt": prompt,
            "vocal_gender": vocal_gender,
            "model": model,
        }
        return self.post(
            "/api/music/generate",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )
```

业务封装原则：

1. 每个方法代表一个接口动作。
2. URL、请求方式、签名要求写在 API 层。
3. 测试用例层只调用 API 方法，不直接调用 `requests`。
4. 返回 `requests.Response`，方便用例同时断言 HTTP 状态码和业务响应体。

## 11. 测试数据管理

测试数据目录：`data/`

CSV 适合简单表格型数据：

```csv
case_id,title,username,password,expected_http_status,expected_success
login_success,valid username and password,${config_username},${config_password},200,true
```

YAML 适合结构化请求体：

```yaml
- case_id: music_generate_success
  title: normal prompt
  input:
    prompt: "happy pop song for a short video"
    vocal_gender: "male"
    model: "chirp-v3-5"
  expected:
    http_status: 200
    success: true
```

用例通过 `pytest.mark.parametrize` 加载多组数据，覆盖正常、异常和边界值场景。

## 12. pytest 用例

用例目录：`tests/`

示例：`tests/test_music.py`

```python
@pytest.mark.music
@pytest.mark.smoke
@pytest.mark.parametrize("case", MUSIC_CASES, ids=lambda case: case["case_id"])
def test_generate_music_cases(music_api, config, require_real_api, case):
    input_data = case["input"]
    response = music_api.generate_music(
        prompt=input_data["prompt"],
        vocal_gender=input_data["vocal_gender"],
        model=input_data["model"],
    )

    assert_status_code(response.status_code, int(case["expected"]["http_status"]))
    body = music_api.response_json(response)
```

推荐断言范围：

1. HTTP 状态码。
2. 业务 code。
3. `data` 是否存在。
4. 关键字段值是否正确。
5. 异常场景是否返回预期错误码或错误信息。

## 13. fixture 管理

公共 fixture 文件：`conftest.py`

当前提供：

1. `config`：读取当前环境配置。
2. `require_real_api`：控制是否允许真实请求后端接口。
3. `token_manager`：session 级 token 管理。
4. `login_api`：登录 API 对象。
5. `music_api`：音乐 API 对象。
6. `user_api`：用户 API 对象。
7. `resource_api`：通用 CRUD API 对象。

默认不发送真实请求。执行真实接口时需要显式增加 `--real-api`，避免密钥或环境未配置时误触发请求。

## 14. pytest.ini 配置

配置文件：`pytest.ini`

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -s -v --strict-markers
markers =
    smoke: core smoke cases
    regression: regression cases
    login: login module cases
    user: user module cases
    music: music module cases
```

marker 执行示例：

```bash
pytest -m smoke --real-api --env test
pytest -m regression --real-api --env test
pytest -m music --real-api --env test
```

## 15. run.py 执行入口

统一执行入口：`run.py`

执行全部用例：

```bash
python3 run.py --env test --real-api
```

执行 smoke 用例并生成 HTML 报告：

```bash
python3 run.py --env test --mark smoke --report html --real-api
```

执行 regression 用例并生成 Allure 结果：

```bash
python3 run.py --env test --mark regression --report allure --real-api
```

不请求真实接口，仅验证用例收集和跳过逻辑：

```bash
python3 run.py --report none
```

## 16. 测试报告

pytest-html：

```bash
python3 run.py --env test --mark smoke --report html --real-api
```

报告路径：

```text
reports/pytest_report_*.html
```

Allure：

```bash
python3 run.py --env test --mark smoke --report allure --real-api
allure serve reports/allure-results
```

报告工具选择：

1. `pytest-html` 安装简单、输出单文件，适合本地快速查看。
2. `Allure` 展示更专业，支持步骤、附件、趋势和 Jenkins 插件集成，更适合团队长期使用。

## 17. Jenkins 集成

Jenkins shell 示例：

```bash
cd /path/to/suno_music_api_auto

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 按团队实际环境写入 config/config.yaml，至少配置：
# device.udid
# security.hmac_secret
# security.aes_secret

python3 run.py --env test --mark smoke --report allure --real-api
```

Jenkins 建议配置：

1. 先在执行环境准备好 `config/config.yaml`。
2. smoke 用例可配置为每次提交触发。
3. regression 用例可配置为每日或每晚定时执行。
4. 构建后归档 `reports/`、`logs/`。
5. 使用 Allure Jenkins Plugin 展示历史趋势。

失败排查路径：

1. Jenkins Console Output：查看 pytest 失败用例和异常栈。
2. `logs/error_*.log`：查看请求异常、超时、签名失败等错误。
3. `logs/info_*.log`：查看请求 URL、headers、参数、响应状态码和完整响应体。
4. `reports/`：查看 HTML 或 Allure 报告。

## 18. requests 脚本迁移规范

原始单接口脚本示例：

```python
import requests

url = "https://xxx.com/api/login"
data = {
    "username": "test",
    "password": "123456",
}
res = requests.post(url, json=data)
print(res.status_code)
print(res.text)
```

迁移到框架后分为四部分。

第一步：环境配置写入 `config/config.yaml`

```yaml
envs:
  test:
    base_url: "https://xxx.com"
    timeout: 15
    verify_ssl: true
```

第二步：接口方法写入 `api/login_api.py`

```python
class LoginAPI(BaseAPI):
    def login(self, username, password):
        return self.post(
            "/api/login",
            json={"username": username, "password": password},
            headers={"Content-Type": "application/json"},
            need_auth=False,
        )
```

第三步：测试数据写入 `data/login_cases.csv`

```csv
case_id,username,password,expected_http_status,expected_success
login_success,test,123456,200,true
login_wrong_password,test,error,200,false
login_empty_username,,123456,200,false
```

第四步：测试用例写入 `tests/test_login.py`

```python
response = login_api.login(case["username"], case["password"])
assert_status_code(response.status_code, 200)
body = login_api.response_json(response)
assert_business_success(body, "code", [0, 200])
```

Suno `de_api_music_generate.py` 的迁移对应关系：

1. `/api/music/generate` 封装到 `api/music_api.py`。
2. `prompt`、`vocal_gender`、`model` 写入 `data/music_generate_cases.yaml`。
3. `get_sign_headers` 迁移到 `core/signature_util.py`。
4. 设备 verify 和 JWT 获取迁移到 `api/device_api.py`。
5. token 缓存和刷新交给 `core/token_util.py`。
6. 用例断言写入 `tests/test_music.py`。

## 19. 常见问题排查

用例全部 skipped：

```text
未添加 --real-api，或缺少 device.udid / security.hmac_secret / security.aes_secret。
```

接口返回 401：

```text
检查 token 是否获取成功，Authorization 是否被添加，设备 verify 是否返回 authorization。
```

签名失败：

```text
检查参与签名的数据是否与请求 body/query 一致，检查 Client-Version、Client-UDID、security.hmac_secret。
```

AES 解密失败：

```text
检查 security.aes_secret 是否正确，确认 response body 确实是加密字符串。
```

pytest 找不到用例：

```text
测试文件必须命名为 test_*.py，测试函数必须命名为 test_*。
```

报告未生成：

```text
检查是否安装 pytest-html 或 allure-pytest，并确认 --report 参数是否为 html 或 allure。
```

Jenkins 本地能跑但 CI 失败：

```text
优先检查 config/config.yaml、网络访问权限、Python 版本、工作目录和依赖安装结果。
```

## 20. 落地路线

第一阶段：核心链路迁移

1. 迁移设备 verify。
2. 迁移用户信息查询。
3. 迁移音乐生成。
4. 迁移任务查询。
5. 形成 smoke 用例集。

第二阶段：接口覆盖扩展

1. 每次迁移 3 到 5 个接口。
2. 每个接口至少覆盖正常、异常、边界值。
3. 对有依赖关系的接口补充链路用例。
4. 对会产生数据的接口补充后置清理。

第三阶段：报告和 CI

1. 本地使用 pytest-html 快速查看。
2. Jenkins 使用 Allure 做趋势报告。
3. smoke 每次提交执行。
4. regression 定时执行。

第四阶段：稳定性和平台化

1. 增加失败重试策略。
2. 增加 Allure 步骤和失败附件。
3. 增加接口耗时统计。
4. 根据 OpenAPI 维护接口覆盖清单。
5. 将旧散脚本逐步下线，统一纳入框架管理。
