import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """
    Instagram / Facebook 应用配置
    在 .env 中配置以下环境变量：
    - FB_APP_ID
    - FB_APP_SECRET
    - FB_REDIRECT_URI
    - IG_GRAPH_API_BASE (可选，默认 https://graph.facebook.com/v21.0)
    - SESSION_SECRET_KEY
    
    Discord 应用配置：
    - DISCORD_CLIENT_ID
    - DISCORD_CLIENT_SECRET
    - DISCORD_REDIRECT_URI (可选，默认 http://localhost:8000/auth/discord/callback)
    - DISCORD_APP_ID (可选)
    """

    FB_APP_ID: str = os.getenv("FB_APP_ID", "")
    FB_APP_SECRET: str = os.getenv("FB_APP_SECRET", "")
    FB_REDIRECT_URI: str = os.getenv("FB_REDIRECT_URI", "http://localhost:8000/auth/callback")
    IG_GRAPH_API_BASE: str = os.getenv("IG_GRAPH_API_BASE", "https://graph.facebook.com/v21.0")
    SESSION_SECRET_KEY: str = os.getenv("SESSION_SECRET_KEY", "change-me")
    
    # Discord OAuth2 配置
    DISCORD_CLIENT_ID: str = os.getenv("DISCORD_CLIENT_ID", "")
    DISCORD_CLIENT_SECRET: str = os.getenv("DISCORD_CLIENT_SECRET", "")
    DISCORD_REDIRECT_URI: str = os.getenv("DISCORD_REDIRECT_URI", "http://localhost:8000/auth/discord/callback")
    DISCORD_APP_ID: str = os.getenv("DISCORD_APP_ID", "")
    
    # Discord Bot Token（用于获取消息和发送消息）
    DISCORD_BOT_TOKEN: str = os.getenv("DISCORD_BOT_TOKEN", "")


settings = Settings()


