"""内容展示类接口封装。

本模块承接首页灵感、热门数据、场景主题等偏内容查询的接口。
"""

import requests

from api.base_api import BaseAPI


class ContentAPI(BaseAPI):
    """首页内容、热门分类和场景主题接口。"""

    def get_hot_categories(self) -> requests.Response:
        """查询热门数据分类。

        来源脚本：
        - `back-end_api/api_hot_data_category.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/hot_data/category`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/hot_data/category",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def get_hot_list(
        self,
        category_id: int | str | None = None,
        page: int | None = None,
        rows: int | None = None,
    ) -> requests.Response:
        """查询热门数据列表。

        来源脚本：
        - `back-end_api/api_hot_data_list.py`
        - `back-end_api_cantest/de_api_hot_data_list.py`
        - `back-end_api_needdecrypt/de_api_hot_data_list.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/hot_data/list`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        params = {}
        if category_id is not None:
            # category_id 只在按分类查询时传递。
            params["category_id"] = category_id
        if page is not None:
            # page/rows 用于分页查询。
            params["page"] = page
        if rows is not None:
            params["rows"] = rows

        return self.get(
            "/api/hot_data/list",
            params=params or None,
            need_auth=True,
            need_sign=True,
            signature_data=params,
        )

    def get_scene_topics(self) -> requests.Response:
        """查询场景主题列表。

        来源脚本：
        - `back-end_api/api_scene_topics_list.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/scene_topics/list`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        return self.get(
            "/api/scene_topics/list",
            need_auth=True,
            need_sign=True,
            signature_data={},
        )

    def get_creative_space_inspiration(
        self,
        sort: str = "rand",
        page: int = 1,
        rows: int = 10,
    ) -> requests.Response:
        """查询创意空间灵感列表。

        来源脚本：
        - `back-end_api/api_creative_space_inspiration.py`

        请求信息：
        - 请求方式： GET
        - 接口路径： `/api/creative_space/inspiration`
        - 认证方式： 需要token
        - 签名要求： 需要 Client-Signature
        """
        params = {
            "sort": sort,
            "page": page,
            "rows": rows,
        }
        return self.get(
            "/api/creative_space/inspiration",
            params=params,
            need_auth=True,
            need_sign=True,
        )

