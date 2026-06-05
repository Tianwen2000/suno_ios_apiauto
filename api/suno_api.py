"""Suno 内部透传类接口封装。"""

import requests

from api.base_api import BaseAPI


class SunoAPI(BaseAPI):
    """`/suno/*` 路径下的任务提交和任务拉取接口。"""

    def fetch_task(self, task_id: str) -> requests.Response:
        """拉取 Suno 任务结果。

        来源脚本：
        - `back-end_api/suno_fetch_taskid.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/suno/fetch/{task_id}`
        - 认证方式： 原脚本带token
        - 签名要求： 默认不签名
        """
        return self.get(
            f"/suno/fetch/{task_id}",
            need_auth=True,
            need_sign=False,
        )

    def submit_lyrics(self, prompt: str) -> requests.Response:
        """提交歌词生成请求到 Suno。

        来源脚本：
        - `back-end_api/suno_submit_lyrics.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/suno/submit/lyrics`
        - 认证方式： 原脚本带token
        - 签名要求： 默认不签名
        """
        payload = {"prompt": prompt}
        return self.post(
            "/suno/submit/lyrics",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=False,
        )

