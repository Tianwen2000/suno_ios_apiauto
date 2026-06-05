"""通用增删改查模板接口封装。

该模块不是从 Suno 原脚本直接迁移的接口，而是保留给后续后台管理类
资源接口做链路用例示例。启用前需要替换为真实后端路径。
"""

import requests

from api.base_api import BaseAPI


class ResourceAPI(BaseAPI):
    """资源增删改查模板接口。"""

    def create_resource(self, payload: dict) -> requests.Response:
        """创建资源模板方法。"""
        return self.post("/api/resource", json=payload, need_auth=True, need_sign=False)

    def get_resource(self, resource_id: str) -> requests.Response:
        """查询资源模板方法。"""
        return self.get(f"/api/resource/{resource_id}", need_auth=True, need_sign=False)

    def update_resource(self, resource_id: str, payload: dict) -> requests.Response:
        """更新资源模板方法。"""
        return self.put(f"/api/resource/{resource_id}", json=payload, need_auth=True, need_sign=False)

    def delete_resource(self, resource_id: str) -> requests.Response:
        """删除资源模板方法。"""
        return self.delete(f"/api/resource/{resource_id}", need_auth=True, need_sign=False)
