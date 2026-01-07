from typing import Any, Dict, Optional

import requests

from app.core.config import settings


class InstagramAPIError(Exception):
    pass


class InstagramClient:
    """
    简单封装 Instagram Graph API 调用。
    这里只演示常用接口，具体字段和权限需要在 Facebook 开发者文档中确认。
    """

    def __init__(self, access_token: str, ig_user_id: Optional[str] = None) -> None:
        self.base_url = settings.IG_GRAPH_API_BASE
        self.access_token = access_token
        self.ig_user_id = ig_user_id

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}/{path.lstrip('/')}"
        params = params or {}
        params.setdefault("access_token", self.access_token)

        resp = requests.request(method, url, params=params, data=data)
        if not resp.ok:
            raise InstagramAPIError(f"{resp.status_code}: {resp.text}")
        return resp.json()

    # === 用户与基础信息 ===
    def get_ig_user(self) -> Dict[str, Any]:
        """
        获取 IG 用户基本信息（需要 business_discovery 等权限时再扩展）。
        """
        if not self.ig_user_id:
            raise InstagramAPIError("ig_user_id is required")
        return self._request(
            "GET",
            f"{self.ig_user_id}",
            params={"fields": "id,username,account_type,followers_count,follows_count,media_count"},
        )

    # === 评论相关 ===
    def get_comments(self, media_id: str) -> Dict[str, Any]:
        return self._request(
            "GET",
            f"{media_id}/comments",
            params={"fields": "id,text,username,timestamp,like_count"},
        )

    def reply_comment(self, media_id: str, message: str) -> Dict[str, Any]:
        # 对媒体发表评论，相当于回复
        return self._request(
            "POST",
            f"{media_id}/comments",
            data={"message": message},
        )

    def hide_comment(self, comment_id: str, hide: bool = True) -> Dict[str, Any]:
        return self._request(
            "POST",
            f"{comment_id}",
            data={"hidden": "true" if hide else "false"},
        )

    def delete_comment(self, comment_id: str) -> Dict[str, Any]:
        return self._request("DELETE", f"{comment_id}")

    # === 媒体发布与获取 ===
    def get_media_list(self) -> Dict[str, Any]:
        if not self.ig_user_id:
            raise InstagramAPIError("ig_user_id is required")
        return self._request(
            "GET",
            f"{self.ig_user_id}/media",
            params={"fields": "id,caption,media_type,media_url,permalink,timestamp"},
        )

    def get_media_insights(self, media_id: str, metric: str) -> Dict[str, Any]:
        # metric 示例：impressions,reach,engagement,saved
        return self._request(
            "GET",
            f"{media_id}/insights",
            params={"metric": metric},
        )

    def create_media_container(
        self,
        media_type: str,
        image_url: Optional[str] = None,
        video_url: Optional[str] = None,
        caption: str = "",
    ) -> Dict[str, Any]:
        """
        创建媒体容器（图片或视频），随后需要 publish_container。
        """
        if not self.ig_user_id:
            raise InstagramAPIError("ig_user_id is required")

        data: Dict[str, Any] = {"caption": caption}
        if media_type == "IMAGE":
            data["image_url"] = image_url
        elif media_type == "VIDEO":
            data["video_url"] = video_url
        else:
            raise InstagramAPIError("Unsupported media_type, use IMAGE or VIDEO")

        return self._request("POST", f"{self.ig_user_id}/media", data=data)

    def publish_container(self, creation_id: str) -> Dict[str, Any]:
        if not self.ig_user_id:
            raise InstagramAPIError("ig_user_id is required")
        return self._request(
            "POST",
            f"{self.ig_user_id}/media_publish",
            data={"creation_id": creation_id},
        )

    # === 提及 ===
    def get_mentions(self) -> Dict[str, Any]:
        if not self.ig_user_id:
            raise InstagramAPIError("ig_user_id is required")
        return self._request(
            "GET",
            f"{self.ig_user_id}/mentioned_media",
            params={"fields": "id,caption,media_type,media_url,permalink,timestamp"},
        )

    # === 消息（需要 IG Messaging 权限+Webhook，下面为占位逻辑） ===
    def send_message(self, ig_user_id_or_psid: str, message: str) -> Dict[str, Any]:
        """
        IG 消息发送通常走 WhatsApp/IG Messaging 入口，使用 /me/messages 等端点。
        具体实现依赖你在 FB 应用里配置的消息产品，这里只做占位示例。
        """
        raise InstagramAPIError(
            "Messaging 需要在 Facebook 开发者后台配置 IG Messaging / Webhook 后按文档实现。"
        )


