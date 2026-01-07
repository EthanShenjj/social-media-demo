from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.core.deps import get_tokens_from_session
from app.api import auth, discord, instagram

app = FastAPI(title="Instagram 管理后台 Demo")

app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET_KEY)

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include Routers
app.include_router(auth.router)
app.include_router(discord.router)
app.include_router(instagram.router)

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    session_tokens = get_tokens_from_session(request)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "logged_in": bool(session_tokens["access_token"]),
            "discord_logged_in": bool(session_tokens["discord_access_token"]),
            "discord_oauth_enabled": bool(settings.DISCORD_CLIENT_ID),
            "discord_client_id": settings.DISCORD_CLIENT_ID,
            "discord_bot_enabled": bool(settings.DISCORD_BOT_TOKEN),
        },
    )

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/api/debug/discord-config")
async def debug_discord_config():
    """调试端点：查看 Discord 配置状态"""
    client_id = settings.DISCORD_CLIENT_ID
    client_secret = settings.DISCORD_CLIENT_SECRET
    redirect_uri = settings.DISCORD_REDIRECT_URI
    bot_token = settings.DISCORD_BOT_TOKEN
    
    return {
        "discord_oauth": {
            "client_id_configured": bool(client_id),
            "client_id_length": len(client_id) if client_id else 0,
            "client_id_preview": f"{client_id[:5]}...{client_id[-3:]}" if client_id and len(client_id) > 8 else "N/A",
            "client_secret_configured": bool(client_secret),
            "client_secret_length": len(client_secret) if client_secret else 0,
            "redirect_uri": redirect_uri,
        },
        "discord_bot": {
            "bot_token_configured": bool(bot_token),
            "bot_token_length": len(bot_token) if bot_token else 0,
        },
        "recommendations": {
            "check_client_id": "访问 https://discord.com/developers/applications → 选择应用 → OAuth2 页面查看 Client ID",
            "check_client_secret": "在 OAuth2 页面点击 'Reset Secret' 可以重置 Client Secret",
            "check_redirect_uri": f"确保在 OAuth2 → Redirects 中添加: {redirect_uri}",
        }
    }
