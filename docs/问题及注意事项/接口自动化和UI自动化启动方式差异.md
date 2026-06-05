# 接口自动化和 UI 自动化启动方式差异

## 1. 现象

当前接口自动化项目可以直接运行：

```bash
python3 run.py
```

之前的 UI 自动化项目需要通过 make 命令启动，例如：

```bash
make test
```

这两种方式本质上都只是“启动测试”，区别在于项目启动前需要准备的事情不同。

## 2. 接口自动化为什么可以直接运行 run.py

接口自动化项目通常比较轻：

1. 不需要启动浏览器。
2. 不需要编译前端页面。
3. 不需要启动本地页面服务。
4. 不需要等待端口可用。
5. 主要依赖 Python、pytest、requests。

当前项目的 `run.py` 主要做三件事：

1. 读取命令行参数。
2. 组装 pytest 参数。
3. 调用 pytest 执行用例。

执行链路可以理解为：

```text
python3 run.py
    -> pytest.main(...)
    -> 执行 tests/
    -> 生成报告
```

所以接口自动化用 `run.py` 启动就足够，简单直接。

## 3. UI 自动化为什么常用 make 命令

UI 自动化项目通常启动步骤更多。

可能需要：

1. 安装前端依赖。
2. 启动前端项目。
3. 启动后端服务或 mock 服务。
4. 等待服务端口可访问。
5. 安装浏览器或浏览器驱动。
6. 执行 Playwright、Selenium 或其他 UI 自动化用例。
7. 生成报告。
8. 测试结束后清理进程。

这些步骤如果每次手动输入会很麻烦，所以常用 `Makefile` 统一管理。

示例：

```makefile
test-ui:
	npm install
	npm run dev &
	npx playwright install
	npx playwright test
```

执行：

```bash
make test-ui
```

实际效果就是让 Makefile 按顺序执行多条命令。

## 4. 简单理解

```text
接口自动化：
启动成本低
只需要跑 Python 测试
run.py 就能完成

UI 自动化：
启动成本高
可能要启动页面、浏览器、服务、驱动
make 更适合管理多个步骤
```

## 5. 接口自动化是否也可以用 make

可以，但不是必须。

如果后续希望命令更短，可以加一个简单的 `Makefile`：

```makefile
test:
	python3 run.py --report none

smoke:
	python3 run.py --mark smoke --report html --real-api

install:
	pip install -r requirements.txt
```

然后可以执行：

```bash
make test
make smoke
make install
```

但对于当前接口自动化项目，保持：

```bash
python3 run.py
```

更加简单、直观，也更适合现阶段维护。

## 6. 当前项目建议

当前 `suno_music_api_auto` 项目建议继续使用 `run.py` 作为统一入口。

常用命令：

```bash
python3 run.py --report none
python3 run.py --env test --mark smoke --report html --real-api
python3 run.py --env test --mark regression --report allure --real-api
```

后续只有在命令变多、步骤变复杂时，再考虑增加 `Makefile`。

## 7. UI 自动化也可以用代码文件启动吗

可以。

UI 自动化并不是只能用 `make` 启动，也可以像接口自动化一样写一个 `run.py` 作为统一入口。

例如 Playwright 项目可以写：

```python
"""UI 自动化统一启动入口。"""

import subprocess
import sys


def main():
    command = [
        "npx",
        "playwright",
        "test",
        "--headed",
    ]

    return subprocess.call(command)


if __name__ == "__main__":
    sys.exit(main())
```

然后执行：

```bash
python3 run.py
```

它和：

```bash
make test-ui
```

本质上都是启动测试，只是入口不同。

## 8. Makefile 和 run.py 的区别

`Makefile` 更适合管理简单的命令编排。

例如：

```makefile
test-ui:
	npm install
	npm run dev &
	npx playwright install
	npx playwright test
```

`run.py` 更适合写稍微复杂一点的启动逻辑。

例如：

1. 判断当前环境。
2. 检查依赖是否安装。
3. 启动前端服务。
4. 等待端口可访问。
5. 执行 Playwright 或 Selenium 用例。
6. 生成测试报告。
7. 测试结束后关闭服务进程。

所以 UI 自动化也可以统一成：

```bash
python3 run.py
```

只是 UI 自动化的 `run.py` 通常会比接口自动化的 `run.py` 更复杂。

## 9. 两类项目的启动链路对比

接口自动化：

```text
python3 run.py
    -> 调用 pytest
    -> 执行接口用例
    -> 生成报告
```

UI 自动化：

```text
python3 run.py
    -> 启动前端服务
    -> 等待页面可访问
    -> 启动浏览器自动化
    -> 执行 UI 用例
    -> 生成报告
    -> 清理服务进程
```

结论：

```text
接口自动化适合直接用 run.py。
UI 自动化也可以用 run.py，但需要在 run.py 中处理更多前置和后置步骤。
Makefile 不是必须，只是一种常见的命令管理方式。
```
