from typing import Dict, Optional
from fastapi import Depends, HTTPException, Request
from app.core.config import settings
from app.clients.instagram import InstagramClient
from app.clients.discord import DiscordClient

def get_tokens_from_session(request: Request) -> Dict[str, Optional[str]]:
    return {
        "access_token": request.session.get("access_token"),
        "ig_user_id": request.session.get("ig_user_id"),
        "discord_access_token": request.session.get("discord_access_token"),
        "discord_user": request.session.get("discord_user"),
    }

def get_client(request: Request) -> InstagramClient:
    tokens = get_tokens_from_session(request)
    if not tokens["access_token"]:
        raise HTTPException(status_code=401, detail="未登录 Instagram，请先完成授权。")
    return InstagramClient(tokens["access_token"], tokens["ig_user_id"])

def get_discord_client() -> DiscordClient:
    """获取 Discord Bot 客户端"""
    if not settings.DISCORD_BOT_TOKEN:
        raise HTTPException(
            status_code=500,
            detail="Discord Bot Token 未配置，请在 .env 文件中设置 DISCORD_BOT_TOKEN"
        )
    return DiscordClient(settings.DISCORD_BOT_TOKEN)
