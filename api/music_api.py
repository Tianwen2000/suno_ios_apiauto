"""音乐业务接口封装。

本模块承接原 `suno_music/back-end_api*` 中所有 `/api/music/*`
以及 `/api/v2/music/style` 相关脚本。测试用例层只调用这里的方法，
不直接拼 URL、不直接写headers、不直接调用 requests。
"""

from typing import Any

import requests

from api.base_api import BaseAPI


class MusicAPI(BaseAPI):
    """音乐生成、歌词、任务、声曲分离等接口。"""

    def generate_music(
        self,
        prompt: str,
        vocal_gender: str = "male",
        model: str = "chirp-v3-5",
        extra_payload: dict[str, Any] | None = None,
    ) -> requests.Response:
        """灵感创作。

        来源脚本：
        - `back-end_api/api_music_generate.py`
        - `back-end_api_cantest/de_api_music_generate.py`
        - `back-end_api_needdecrypt/de_api_music_generate.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/generate`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {
            "prompt": prompt,
            "vocal_gender": vocal_gender,
            "model": model,
        }
        if extra_payload:
            # 兼容接口新增字段，避免频繁修改方法签名。
            payload.update(extra_payload)

        return self.post(
            "/api/music/generate",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def custom_generate_music(
        self,
        prompt: str,
        tags: str,
        title: str,
        vocal_gender: str = "female",
        mv: str = "chirp-v4",
        topic_id: int = 1,
        extra_payload: dict[str, Any] | None = None,
    ) -> requests.Response:
        """高级创作。

        来源脚本：
        - `back-end_api/api_music_custom_generate.py`
        - `back-end_api_cantest/de_api_music_custom_generate.py`
        - `back-end_api_needdecrypt/de_api_music_custom_generate.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/custom_generate`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {
            "prompt": prompt,
            "tags": tags,
            "mv": mv,
            "topic_id": topic_id,
            "vocal_gender": vocal_gender,
            "title": title,
        }
        if extra_payload:
            # 保留扩展入口，适配后端新增参数。
            payload.update(extra_payload)

        return self.post(
            "/api/music/custom_generate",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def generate_lyrics(self, prompt: str) -> requests.Response:
        """发起歌词生成任务。

        来源脚本：
        - `back-end_api/api_music_lyrics.py`
        - `back-end_api_cantest/de_api_music_lyrics.py`
        - `back-end_api_needdecrypt/de_api_music_lyrics.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/lyrics`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {"prompt": prompt}
        return self.post(
            "/api/music/lyrics",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def get_lyrics_result(self, lyrics_id: str) -> requests.Response:
        """查询歌词生成结果。

        来源脚本：
        - `back-end_api/api_music_lyrics.py` 注释中的 GET 示例
        - `decrypt_signature.py::get_lyrics_result`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/lyrics`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature，签名参数为 `id`
        """
        params = {"id": lyrics_id}
        return self.get(
            "/api/music/lyrics",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def get_music(self, ids: str, base64_output: bool = False) -> requests.Response:
        """查询音乐详情/任务结果。

        来源脚本：
        - `back-end_api/api_music_get.py`
        - `back-end_api_cantest/api_music_get.py`
        - `decrypt_signature.py::get_task_result`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/get`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature，签名参数包含 `ids`
        """
        params = {"ids": ids, "base64": str(base64_output).lower()}
        return self.get(
            "/api/music/get",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def get_music_info(self, ids: str) -> requests.Response:
        """查询音乐信息。

        来源脚本：
        - `back-end_api/api_music_info.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/info`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        params = {"ids": ids}
        return self.get(
            "/api/music/info",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def get_task_info(self, task_id: int | str) -> requests.Response:
        """兼容旧框架命名的任务查询方法。

        说明：
        - 旧骨架中曾提供 `get_task_info(task_id)` 方法。
        - 原散脚本中实际用于查询任务结果的是 `/api/music/get?ids=...`。
        - 这里保留别名，避免后续用例调用旧方法时报错。
        """
        return self.get_music(ids=str(task_id), base64_output=False)

    def update_music_task_info(
        self,
        task_id: int | str,
        title: str,
        lyric: str = "",
        image_url: str = "",
    ) -> requests.Response:
        """修改音乐任务信息。

        来源脚本：
        - `back-end_api/api_music_task_info.py`
        - `back-end_api_needdecrypt/de_api_music_task_info.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/task/info`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload: dict[str, Any] = {
            "task_id": task_id,
            "title": title,
            "lyric": lyric,
        }
        if image_url:
            # image_url 是可选字段，只在修改封面时传递。
            payload["image_url"] = image_url

        return self.post(
            "/api/music/task/info",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def create_task_mp4(self, task_id: int | str) -> requests.Response:
        """生成音乐任务 MP4。

        来源脚本：
        - `back-end_api/api_music_task_mp4.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/task/mp4`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {"task_id": task_id}
        return self.post(
            "/api/music/task/mp4",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def upload_audio_by_url(self, url: str, timeout: int = 60) -> requests.Response:
        """通过音频 URL 上传/导入音频。

        来源脚本：
        - `back-end_api/api_music_upload_audio.py`
        - `back-end_api_cantest/de_api_music_upload_audio.py`
        - `back-end_api_needdecrypt/de_api_music_upload_audio.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/upload_audio`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        # 该接口会让后端主动拉取外部音频资源，耗时通常高于普通接口。
        # 这里单独放宽 timeout，避免 15 秒默认值导致误判。
        payload = {"url": url}
        return self.post(
            "/api/music/upload_audio",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
            timeout=timeout,
        )

    def get_upload_audio_info(self, upload_id: str) -> requests.Response:
        """查询通过 URL 导入音频后的任务信息。

        来源文档：
        - `back-end_api/openapi.json`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/upload_audio`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature，签名参数为 `id`
        """
        params = {"id": upload_id}
        return self.get(
            "/api/music/upload_audio",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def create_stem(self, music_id: int | str) -> requests.Response:
        """创建声曲分离任务。

        来源脚本：
        - `back-end_api/api_music_stem.py`
        - `back-end_api_cantest2/de_api_music_stem.py`
        - `back-end_api_needdecrypt/de_api_music_stem.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/stem`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {"music_id": str(music_id)}
        return self.post(
            "/api/music/stem",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def create_stem_all(self, music_id: int | str) -> requests.Response:
        """创建全轨声曲分离任务。

        来源脚本：
        - `back-end_api/api_music_stem_all.py`
        - `back-end_api_cantest2/de_api_music_stem_all.py`
        - `back-end_api_needdecrypt/de_api_music_stem_all.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/stem/all`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {"music_id": str(music_id)}
        return self.post(
            "/api/music/stem/all",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def get_stem_task(self, task_id: int | str) -> requests.Response:
        """查询声曲分离任务。

        来源脚本：
        - `back-end_api/api_music_stem_task_id.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/stem/task/{task_id}`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            f"/api/music/stem/task/{task_id}",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def get_voice_separate_result(self, ids: str) -> requests.Response:
        """查询人声分离结果。

        来源脚本：
        - `back-end_api/api_music_voice_separate.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/voice/separate`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature，签名参数为 `ids`
        """
        params = {"ids": ids}
        return self.get(
            "/api/music/voice/separate",
            params=params,
            need_auth=True,
            need_sign=True,
        )

    def create_voice_separate_job(
        self,
        path: str,
        title: str,
        duration: int,
    ) -> requests.Response:
        """创建人声分离任务。

        来源脚本：
        - `back-end_api/api_music_voice_separate_job.py`
        - `back-end_api_cantest2/de_api_music_voice_separate_job.py`
        - `back-end_api_needdecrypt/de_api_music_voice_separate_job.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/music/voice/separate/job`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        payload = {
            "path": path,
            "title": title,
            "duration": duration,
        }
        return self.post(
            "/api/music/voice/separate/job",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=True,
            need_sign=True,
        )

    def get_voice_source_url(self, source_id: int | str) -> requests.Response:
        """获取人声分离资源临时 URL。

        来源脚本：
        - `back-end_api/api_music_voice_source_id.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/music/voice/source/{source_id}`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            f"/api/music/voice/source/{source_id}",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def get_music_style(self, tags: str) -> requests.Response:
        """获取/生成音乐风格。

        来源脚本：
        - `back-end_api/api_v2_music_style.py`

        请求信息：
        - 请求方式： POST
        - 接口路径： `/api/v2/music/style`
        - 认证方式： 原脚本备注为不需要token
        - 签名要求： 默认不签名
        """
        payload = {"tags": tags}
        return self.post(
            "/api/v2/music/style",
            json=payload,
            headers={"Content-Type": "application/json"},
            need_auth=False,
            need_sign=False,
        )
