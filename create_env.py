#!/usr/bin/env python3
"""
创建 .env 文件的辅助脚本
运行此脚本会在项目根目录创建 .env 文件
"""
import os

def create_env_file():
    """创建 .env 文件"""
    env_content = """# ============================================
# Instagram / Facebook 应用配置
# ============================================
# 在 Facebook 开发者后台创建应用后获取：
# https://developers.facebook.com/apps/
FB_APP_ID=你的应用ID
FB_APP_SECRET=你的应用密钥
FB_REDIRECT_URI=http://localhost:8000/auth/callback
SESSION_SECRET_KEY=请替换为一个复杂的随机字符串
IG_GRAPH_API_BASE=https://graph.facebook.com/v21.0

# ============================================
# Discord OAuth2 配置（用于用户登录）
# ============================================
# 在 Discord 开发者后台创建应用后获取：
# https://discord.com/developers/applications
# 1. 选择你的应用
# 2. 进入 OAuth2 页面
# 3. 复制 Client ID 和 Client Secret
# 4. 在 Redirects 中添加: http://localhost:8000/auth/discord/callback
DISCORD_CLIENT_ID=你的Discord应用客户端ID
DISCORD_CLIENT_SECRET=你的Discord应用客户端密钥
DISCORD_REDIRECT_URI=http://localhost:8000/auth/discord/callback

# ============================================
# Discord Bot Token（用于消息管理功能）
# ============================================
# 在 Discord 开发者后台：
# 1. 选择你的应用
# 2. 进入 Bot 页面
# 3. 点击 Add Bot（如果还没有）
# 4. 复制 Token
# 5. 启用 MESSAGE CONTENT INTENT（必需，用于读取消息内容）
DISCORD_BOT_TOKEN=你的Discord Bot Token
"""
    
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    
    if os.path.exists(env_path):
        response = input(f".env 文件已存在，是否覆盖？(y/N): ")
        if response.lower() != 'y':
            print("已取消创建 .env 文件")
            return
    
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print(f"✅ .env 文件已创建: {env_path}")
        print("\n📝 下一步：")
        print("1. 打开 .env 文件")
        print("2. 替换所有 '你的XXX' 为实际的值")
        print("3. 保存文件")
        print("\n💡 提示：")
        print("- Discord Client ID 和 Secret: https://discord.com/developers/applications")
        print("- Facebook App ID 和 Secret: https://developers.facebook.com/apps/")
    except PermissionError:
        print("❌ 权限不足，无法创建 .env 文件")
        print("\n请手动创建 .env 文件，内容如下：\n")
        print(env_content)
    except Exception as e:
        print(f"❌ 创建 .env 文件失败: {e}")
        print("\n请手动创建 .env 文件，内容如下：\n")
        print(env_content)

if __name__ == "__main__":
    create_env_file()

