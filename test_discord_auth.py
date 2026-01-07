#!/usr/bin/env python3
"""
Discord OAuth2 配置测试脚本
用于测试 Client ID 和 Client Secret 是否正确
"""
import sys
import os
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings

def test_discord_config():
    """测试 Discord 配置"""
    print("=" * 60)
    print("Discord OAuth2 配置测试")
    print("=" * 60)
    
    client_id = settings.DISCORD_CLIENT_ID
    client_secret = settings.DISCORD_CLIENT_SECRET
    redirect_uri = settings.DISCORD_REDIRECT_URI
    
    print(f"\n当前配置：")
    print(f"Client ID: {client_id[:10]}...{client_id[-5:] if len(client_id) > 15 else client_id}")
    print(f"Client Secret: {client_id[:10]}...{client_secret[-5:] if len(client_secret) > 15 else client_secret}")
    print(f"Redirect URI: {redirect_uri}")
    
    # 检查格式
    print(f"\n格式检查：")
    issues = []
    
    if not client_id or client_id == "你的Discord应用客户端ID":
        issues.append("❌ Client ID 未配置或仍是占位符")
    elif len(client_id) < 15:
        issues.append(f"⚠️  Client ID 长度异常: {len(client_id)} 字符（通常应该是 18-19 位数字）")
    elif not client_id.isdigit():
        issues.append("⚠️  Client ID 包含非数字字符（应该是纯数字）")
    
    if not client_secret or client_secret == "你的Discord应用客户端密钥":
        issues.append("❌ Client Secret 未配置或仍是占位符")
    elif len(client_secret) < 30:
        issues.append(f"⚠️  Client Secret 长度异常: {len(client_secret)} 字符（通常应该是 32 字符）")
    
    # 检查是否有空格或引号
    if client_id.startswith('"') or client_id.startswith("'") or client_id.endswith('"') or client_id.endswith("'"):
        issues.append("❌ Client ID 包含引号，请移除引号")
    if client_secret.startswith('"') or client_secret.startswith("'") or client_secret.endswith('"') or client_secret.endswith("'"):
        issues.append("❌ Client Secret 包含引号，请移除引号")
    
    if " " in client_id.strip():
        issues.append("❌ Client ID 包含空格")
    if " " in client_secret.strip():
        issues.append("❌ Client Secret 包含空格")
    
    if issues:
        print("\n发现以下问题：")
        for issue in issues:
            print(f"  {issue}")
        return False
    
    print("✅ 格式检查通过")
    
    # 尝试使用配置获取 token（使用无效的 code，只是为了测试配置是否正确）
    print(f"\n测试 API 连接...")
    token_url = "https://discord.com/api/oauth2/token"
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "authorization_code",
        "code": "test_invalid_code_for_config_check",
        "redirect_uri": redirect_uri,
    }
    
    try:
        resp = requests.post(token_url, data=data)
        error_text = resp.text
        
        if "invalid_client" in error_text.lower():
            print("❌ invalid_client 错误")
            print("\n这通常意味着：")
            print("1. Client ID 或 Client Secret 不正确")
            print("2. Client ID 和 Client Secret 来自不同的应用")
            print("3. Client Secret 已过期或被重置")
            print("\n解决方案：")
            print("1. 访问 https://discord.com/developers/applications")
            print("2. 选择你的应用")
            print("3. 进入 OAuth2 页面，确认 Client ID")
            print("4. 如果 Client Secret 不确定，点击 'Reset Secret' 重置")
            print("5. 更新 .env 文件中的值")
            return False
        elif "invalid_grant" in error_text.lower():
            print("✅ 配置正确！")
            print("（invalid_grant 是预期的，因为我们使用了测试 code）")
            return True
        else:
            print(f"⚠️  未知响应: {error_text[:200]}")
            return False
    except Exception as e:
        print(f"❌ 网络错误: {e}")
        return False

if __name__ == "__main__":
    success = test_discord_config()
    print("\n" + "=" * 60)
    if success:
        print("✅ 配置测试通过！")
    else:
        print("❌ 配置测试失败，请检查上述问题")
    print("=" * 60)

