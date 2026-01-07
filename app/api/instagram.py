from typing import Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from app.clients.instagram import InstagramClient, InstagramAPIError
from app.core.deps import get_client

router = APIRouter(prefix="/api", tags=["instagram"])

@router.get("/comments/{media_id}")
async def api_get_comments(media_id: str, client: InstagramClient = Depends(get_client)):
    try:
        return client.get_comments(media_id)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/comments/{media_id}/reply")
async def api_reply_comment(media_id: str, body: Dict[str, str], client: InstagramClient = Depends(get_client)):
    message = body.get("message", "")
    if not message:
        raise HTTPException(status_code=400, detail="message 不能为空")
    try:
        return client.reply_comment(media_id, message)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/comments/{comment_id}/hide")
async def api_hide_comment(comment_id: str, body: Dict[str, bool], client: InstagramClient = Depends(get_client)):
    hide = body.get("hide", True)
    try:
        return client.hide_comment(comment_id, hide)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/comments/{comment_id}")
async def api_delete_comment(comment_id: str, client: InstagramClient = Depends(get_client)):
    try:
        return client.delete_comment(comment_id)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/media")
async def api_media_list(client: InstagramClient = Depends(get_client)):
    try:
        return client.get_media_list()
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/media/publish")
async def api_media_publish(body: Dict[str, str], client: InstagramClient = Depends(get_client)):
    media_type = body.get("media_type", "IMAGE")
    image_url = body.get("image_url")
    video_url = body.get("video_url")
    caption = body.get("caption", "")

    try:
        container = client.create_media_container(
            media_type=media_type,
            image_url=image_url,
            video_url=video_url,
            caption=caption,
        )
        creation_id = container.get("id")
        if not creation_id:
            raise InstagramAPIError("创建媒体容器失败")
        publish_result = client.publish_container(creation_id)
        return {"container": container, "publish": publish_result}
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/insights/{media_id}")
async def api_media_insights(media_id: str, metric: str, client: InstagramClient = Depends(get_client)):
    try:
        return client.get_media_insights(media_id, metric)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/mentions")
async def api_mentions(client: InstagramClient = Depends(get_client)):
    try:
        return client.get_mentions()
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/messages/send")
async def api_send_message(body: Dict[str, str], client: InstagramClient = Depends(get_client)):
    recipient = body.get("recipient", "")
    message = body.get("message", "")
    if not recipient or not message:
        raise HTTPException(status_code=400, detail="recipient 和 message 不能为空")
    try:
        client.send_message(recipient, message)
    except InstagramAPIError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"placeholder": True, "detail": "请在真实项目中按 IG Messaging 文档实现"}
