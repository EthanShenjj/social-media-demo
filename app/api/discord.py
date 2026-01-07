from typing import Dict, Optional, List
from fastapi import APIRouter, Depends, HTTPException, Request
from app.clients.discord import DiscordClient, DiscordAPIError
from app.core.deps import get_discord_client, get_tokens_from_session
import requests

router = APIRouter(prefix="/api/discord", tags=["discord"])

@router.get("/me")
async def api_discord_me(request: Request):
    discord_token = request.session.get("discord_access_token")
    if not discord_token:
        raise HTTPException(status_code=401, detail="未登录 Discord")
    
    user_url = "https://discord.com/api/users/@me"
    headers = {"Authorization": f"Bearer {discord_token}"}
    resp = requests.get(user_url, headers=headers)
    
    if not resp.ok:
        raise HTTPException(status_code=400, detail="获取用户信息失败")
    
    return resp.json()

@router.get("/bot/info")
async def api_discord_bot_info(client: DiscordClient = Depends(get_discord_client)):
    """获取 Bot 自身的详细信息"""
    try:
        return client.get_bot_info()
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/guilds")
async def api_discord_guilds(client: DiscordClient = Depends(get_discord_client)):
    try:
        return client.get_guilds()
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/guilds/{guild_id}/channels")
async def api_discord_guild_channels(
    guild_id: str,
    client: DiscordClient = Depends(get_discord_client),
):
    try:
        return client.get_guild_channels(guild_id)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/channels/{channel_id}/messages")
async def api_discord_channel_messages(
    channel_id: str,
    limit: int = 50,
    before: Optional[str] = None,
    after: Optional[str] = None,
    client: DiscordClient = Depends(get_discord_client),
):
    try:
        return client.get_channel_messages(channel_id, limit, before, after)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/channels/{channel_id}/messages")
async def api_discord_send_message(
    channel_id: str,
    body: Dict[str, str],
    client: DiscordClient = Depends(get_discord_client),
):
    content = body.get("content", "")
    reply_to_message_id = body.get("reply_to_message_id")
    
    if not content:
        raise HTTPException(status_code=400, detail="消息内容不能为空")
    
    try:
        return client.send_message(channel_id, content, reply_to_message_id)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/channels/{channel_id}")
async def api_discord_channel_info(
    channel_id: str,
    client: DiscordClient = Depends(get_discord_client),
):
    try:
        return client.get_channel(channel_id)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/dm/channels")
async def api_discord_dm_channels(client: DiscordClient = Depends(get_discord_client)):
    try:
        return client.get_user_dm_channels()
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/dm/create")
async def api_discord_create_dm(
    body: Dict[str, str],
    client: DiscordClient = Depends(get_discord_client),
):
    user_id = body.get("user_id", "")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id 不能为空")
    
    try:
        return client.create_dm_channel(user_id)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/dm/channels/{channel_id}/messages")
async def api_discord_dm_messages(
    channel_id: str,
    limit: int = 50,
    before: Optional[str] = None,
    after: Optional[str] = None,
    client: DiscordClient = Depends(get_discord_client),
):
    try:
        return client.get_dm_messages(channel_id, limit, before, after)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/dm/channels/{channel_id}/messages")
async def api_discord_send_dm(
    channel_id: str,
    body: Dict[str, str],
    client: DiscordClient = Depends(get_discord_client),
):
    content = body.get("content", "")
    reply_to_message_id = body.get("reply_to_message_id")
    
    if not content:
        raise HTTPException(status_code=400, detail="消息内容不能为空")
    
    try:
        return client.send_dm(channel_id, content, reply_to_message_id)
    except DiscordAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))
