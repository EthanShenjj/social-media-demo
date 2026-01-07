from typing import Optional
from urllib.parse import urlencode
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import requests
import os

from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")

@router.get("/login")
async def auth_login():
    scopes = [
        "instagram_basic",
        "instagram_content_publish",
        "pages_show_list",
        "pages_read_engagement",
        "instagram_manage_insights",
        "instagram_manage_comments",
        "public_profile",
    ]
    scope_str = ",".join(scopes)
    auth_url = (
        "https://www.facebook.com/v21.0/dialog/oauth"
        f"?client_id={settings.FB_APP_ID}"
        f"&redirect_uri={settings.FB_REDIRECT_URI}"
        f"&scope={scope_str}"
        "&response_type=code"
    )
    return RedirectResponse(auth_url)

@router.get("/login_instagram")
async def auth_login_instagram():
    scopes = [
        "instagram_business_basic",
        "instagram_business_content_publish",
        "instagram_business_manage_comments",
        "instagram_business_manage_messages",
    ]
    scope_str = ",".join(scopes)
    auth_url = (
        "https://www.facebook.com/v21.0/dialog/oauth"
        f"?client_id={settings.FB_APP_ID}"
        f"&redirect_uri={settings.FB_REDIRECT_URI}"
        f"&scope={scope_str}"
        "&response_type=code"
    )
    return RedirectResponse(auth_url)

@router.get("/callback")
async def auth_callback(request: Request, code: Optional[str] = None, error: Optional[str] = None):
    if error:
        return JSONResponse({"error": error}, status_code=400)
    if not code:
        return JSONResponse({"error": "缺少 code 参数"}, status_code=400)

    token_url = "https://graph.facebook.com/v21.0/oauth/access_token"
    resp = requests.get(
        token_url,
        params={
            "client_id": settings.FB_APP_ID,
            "redirect_uri": settings.FB_REDIRECT_URI,
            "client_secret": settings.FB_APP_SECRET,
            "code": code,
        },
    )
    if not resp.ok:
        return JSONResponse({"error": "获取 access_token 失败", "detail": resp.text}, status_code=400)
    token_data = resp.json()
    access_token = token_data["access_token"]

    me_accounts = requests.get(
        "https://graph.facebook.com/v21.0/me/accounts",
        params={"access_token": access_token},
    )
    ig_user_id: Optional[str] = None
    if me_accounts.ok:
        pages = me_accounts.json().get("data", [])
        for page in pages:
            page_id = page.get("id")
            if not page_id:
                continue
            page_detail = requests.get(
                f"https://graph.facebook.com/v21.0/{page_id}",
                params={
                    "fields": "instagram_business_account",
                    "access_token": access_token,
                },
            )
            if page_detail.ok:
                ig_account = page_detail.json().get("instagram_business_account")
                if ig_account and ig_account.get("id"):
                    ig_user_id = ig_account["id"]
                    break

    request.session["access_token"] = access_token
    request.session["ig_user_id"] = ig_user_id

    return RedirectResponse(url="/")

@router.post("/logout")
async def auth_logout(request: Request):
    request.session.clear()
    return JSONResponse({"success": True})

@router.get("/discord/login")
async def auth_discord_login(request: Request):
    if not settings.DISCORD_CLIENT_ID:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": "Discord OAuth 登录未配置。请在 .env 文件中设置 DISCORD_CLIENT_ID 和 DISCORD_CLIENT_SECRET，或在 Discord 开发者后台创建应用。",
                "back_url": "/",
            },
            status_code=500
        )
    
    scopes = ["identify", "email"]
    scope_str = " ".join(scopes)
    params = {
        "client_id": settings.DISCORD_CLIENT_ID,
        "redirect_uri": settings.DISCORD_REDIRECT_URI,
        "response_type": "code",
        "scope": scope_str,
    }
    auth_url = "https://discord.com/api/oauth2/authorize?" + urlencode(params)
    return RedirectResponse(auth_url)

@router.get("/discord/callback")
async def auth_discord_callback(request: Request, code: Optional[str] = None, error: Optional[str] = None):
    if error:
        error_msg = f"Discord 授权失败: {error}"
        if error == "access_denied":
            error_msg = "用户取消了 Discord 授权"
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": error_msg,
                "back_url": "/",
            },
            status_code=400
        )
    
    if not code:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": "缺少授权码 (code) 参数",
                "back_url": "/",
            },
            status_code=400
        )

    if not settings.DISCORD_CLIENT_ID or not settings.DISCORD_CLIENT_SECRET:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": "Discord 配置不完整，请检查 .env 文件中的 DISCORD_CLIENT_ID 和 DISCORD_CLIENT_SECRET",
                "back_url": "/",
            },
            status_code=500
        )

    token_url = "https://discord.com/api/oauth2/token"
    data = {
        "client_id": settings.DISCORD_CLIENT_ID,
        "client_secret": settings.DISCORD_CLIENT_SECRET,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": settings.DISCORD_REDIRECT_URI,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    
    try:
        resp = requests.post(token_url, data=data, headers=headers)
        if not resp.ok:
            error_detail = resp.text
            try:
                error_json = resp.json()
                error_detail = error_json.get("error_description", error_json.get("error", error_detail))
            except:
                pass
            
            # 常见错误诊断
            if "invalid_client" in error_detail.lower():
                client_id = settings.DISCORD_CLIENT_ID
                client_secret = settings.DISCORD_CLIENT_SECRET
                client_id_status = "已配置" if client_id else "未配置"
                client_secret_status = "已配置" if client_secret else "未配置"
                
                issues = []
                if not client_id or client_id == "你的Discord应用客户端ID":
                    issues.append("Client ID 未配置或仍是占位符")
                elif len(client_id) < 15:
                    issues.append(f"Client ID 长度异常: {len(client_id)} 字符")
                elif not client_id.isdigit():
                    issues.append("Client ID 包含非数字字符")
                
                if not client_secret or client_secret == "你的Discord应用客户端密钥":
                    issues.append("Client Secret 未配置或仍是占位符")
                elif len(client_secret) != 32:
                    issues.append(f"Client Secret 长度异常: {len(client_secret)} 字符（通常应该是 32 字符）")
                
                issues_text = "\n   - ".join(issues) if issues else "未发现明显格式问题"
                
                error_msg = (
                    f"Discord Client ID 或 Client Secret 错误！\n\n"
                    f"配置状态：\n"
                    f"- Client ID: {client_id_status} ({len(client_id) if client_id else 0} 字符)\n"
                    f"- Client Secret: {client_secret_status} ({len(client_secret) if client_secret else 0} 字符)\n\n"
                    f"格式检查：\n   - {issues_text}\n\n"
                    f"解决步骤：\n"
                    f"1. 访问 Discord 开发者后台：https://discord.com/developers/applications\n"
                    f"2. 选择正确的应用\n"
                    f"3. 进入 OAuth2 页面：\n"
                    f"   - 复制 Client ID\n"
                    f"   - 重置并复制新的 Client Secret（确保不是 Public Key）\n"
                    f"4. 编辑 .env 文件并重启应​​用\n\n"
                    f"原始错误信息: {error_detail}"
                )
            elif "invalid_grant" in error_detail.lower():
                error_msg = "授权码无效或已过期，请重新登录"
            elif "redirect_uri_mismatch" in error_detail.lower() or "redirect_uri" in error_detail.lower():
                error_msg = f"重定向 URI 不匹配！当前配置: {settings.DISCORD_REDIRECT_URI}"
            else:
                error_msg = f"获取 access_token 失败: {error_detail}"
            
            return templates.TemplateResponse(
                "error.html",
                {
                    "request": request,
                    "error": error_msg,
                    "back_url": "/",
                },
                status_code=400
            )
        
        token_data = resp.json()
        discord_access_token = token_data.get("access_token")
        
        if not discord_access_token:
            return templates.TemplateResponse(
                "error.html",
                {
                    "request": request,
                    "error": "未获取到 access_token",
                    "back_url": "/",
                },
                status_code=400
            )

        user_url = "https://discord.com/api/users/@me"
        user_headers = {"Authorization": f"Bearer {discord_access_token}"}
        user_resp = requests.get(user_url, headers=user_headers)
        
        discord_user = None
        if user_resp.ok:
            discord_user = user_resp.json()

        request.session["discord_access_token"] = discord_access_token
        if discord_user:
            request.session["discord_user"] = discord_user

        return RedirectResponse(url="/")
    
    except Exception as e:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error": f"网络请求失败: {str(e)}",
                "back_url": "/",
            },
            status_code=500
        )

@router.post("/discord/logout")
async def auth_discord_logout(request: Request):
    request.session.pop("discord_access_token", None)
    request.session.pop("discord_user", None)
    return JSONResponse({"success": True})
