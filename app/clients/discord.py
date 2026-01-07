"""
Discord Bot API 客户端封装
用于获取频道消息、私聊消息并支持回复
"""
from typing import Dict, List, Optional, Any
import requests


class DiscordAPIError(Exception):
    """Discord API 错误"""
    pass


class DiscordClient:
    """
    Discord Bot API 客户端
    使用 Bot Token 访问 Discord REST API
    """
    
    API_BASE = "https://discord.com/api/v10"
    
    def __init__(self, bot_token: str):
        """
        初始化 Discord 客户端
        
        Args:
            bot_token: Discord Bot Token
        """
        if not bot_token:
            raise DiscordAPIError("Bot Token 不能为空")
        self.bot_token = bot_token
        self.headers = {
            "Authorization": f"Bot {bot_token}",
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (https://github.com/discord/discord-api-docs, v1.0.0)",
        }
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """发送请求到 Discord API"""
        url = f"{self.API_BASE}{endpoint}"
        resp = requests.request(method, url, headers=self.headers, **kwargs)
        
        if not resp.ok:
            error_msg = resp.text
            try:
                error_json = resp.json()
                # Discord 细化错误解析
                message = error_json.get("message", "")
                code = error_json.get("code", "")
                errors = error_json.get("errors", "")
                error_msg = f"Discord Error {code}: {message}"
                if errors:
                    error_msg += f" Details: {errors}"
            except:
                pass
            raise DiscordAPIError(error_msg)
        
        # 204 No Content 响应没有 body
        if resp.status_code == 204:
            return {}
        
        return resp.json()
    
    # === 服务器（Guild）相关 ===
    def get_guilds(self) -> List[Dict[str, Any]]:
        """
        获取 Bot 加入的所有服务器（需要 Bot 有权限）
        注意：Bot Token 无法直接获取用户加入的服务器，需要使用 OAuth2
        """
        return self._request("GET", "/users/@me/guilds")
    
    def get_guild_channels(self, guild_id: str) -> List[Dict[str, Any]]:
        """获取服务器的所有频道"""
        return self._request("GET", f"/guilds/{guild_id}/channels")
    
    # === 频道消息相关 ===
    def get_channel_messages(
        self,
        channel_id: str,
        limit: int = 50,
        before: Optional[str] = None,
        after: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        获取频道消息
        
        Args:
            channel_id: 频道 ID
            limit: 返回消息数量（1-100）
            before: 获取此消息 ID 之前的消息
            after: 获取此消息 ID 之后的消息
        """
        params = {"limit": min(max(limit, 1), 100)}
        if before:
            params["before"] = before
        if after:
            params["after"] = after
        
        return self._request("GET", f"/channels/{channel_id}/messages", params=params)
    
    def send_message(
        self,
        channel_id: str,
        content: str,
        reply_to_message_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        发送消息到频道
        
        Args:
            channel_id: 频道 ID
            content: 消息内容
            reply_to_message_id: 要回复的消息 ID（可选）
        """
        data = {"content": content}
        if reply_to_message_id:
            data["message_reference"] = {
                "message_id": reply_to_message_id,
                "channel_id": channel_id,
            }
        
        return self._request("POST", f"/channels/{channel_id}/messages", json=data)
    
    def delete_message(self, channel_id: str, message_id: str) -> None:
        """删除消息"""
        self._request("DELETE", f"/channels/{channel_id}/messages/{message_id}")
    
    def edit_message(
        self,
        channel_id: str,
        message_id: str,
        content: str,
    ) -> Dict[str, Any]:
        """编辑消息"""
        return self._request(
            "PATCH",
            f"/channels/{channel_id}/messages/{message_id}",
            json={"content": content},
        )
    
    # === 私聊（DM）相关 ===
    def get_user_dm_channels(self) -> List[Dict[str, Any]]:
        """
        获取 Bot 的私聊频道列表
        注意：Bot Token 只能获取 Bot 自己创建的 DM 频道
        """
        return self._request("GET", "/users/@me/channels")
    
    def create_dm_channel(self, user_id: str) -> Dict[str, Any]:
        """
        创建与指定用户的私聊频道
        
        Args:
            user_id: 目标用户 ID
        """
        return self._request(
            "POST",
            "/users/@me/channels",
            json={"recipient_id": user_id},
        )
    
    def get_dm_messages(
        self,
        channel_id: str,
        limit: int = 50,
        before: Optional[str] = None,
        after: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        获取私聊消息（与 get_channel_messages 相同，但用于 DM 频道）
        """
        return self.get_channel_messages(channel_id, limit, before, after)
    
    def send_dm(
        self,
        channel_id: str,
        content: str,
        reply_to_message_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        发送私聊消息（与 send_message 相同，但用于 DM 频道）
        """
        return self.send_message(channel_id, content, reply_to_message_id)
    
    # === 频道信息 ===
    def get_channel(self, channel_id: str) -> Dict[str, Any]:
        """获取频道信息"""
        return self._request("GET", f"/channels/{channel_id}")
    
    # === 用户信息（使用 Bot Token 可以获取用户基本信息）===
    def get_user(self, user_id: str) -> Dict[str, Any]:
        """获取用户信息"""
        return self._request("GET", f"/users/{user_id}")

    def get_bot_info(self) -> Dict[str, Any]:
        """获取当前 Bot 的详细信息"""
        return self._request("GET", "/users/@me")

