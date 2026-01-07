#!/usr/bin/env python3
"""
配置检查脚本
用于验证 Discord 配置是否正确
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings

def check_discord_config():
    """检查 Discord 配置"""
    print("=" * 60)
    print("Discord 配置检查")
    print("=" * 60)
    
    # 使用 config.py 中的设置（包含默认值）
    client_id = settings.DISCORD_CLIENT_ID
    client_secret = settings.DISCORD_CLIENT_SECRET
    redirect_uri = settings.DISCORD_REDIRECT_URI
    bot_token = settings.DISCORD_BOT_TOKEN
    
    print(f"\n1. Client ID:")
    if client_id:
        masked_id = f"{client_id[:10]}...{client_id[-5:]}" if len(client_id) > 15 else client_id
        print(f"   ✓ 已配置: {masked_id}")
        print(f"   长度: {len(client_id)} 字符")
        # 检查是否是默认值
        if client_id == "1458283794338549877":
            print("   ⚠️  注意：这是代码中的默认值，建议在 .env 文件中配置你自己的值")
    else:
        print("   ✗ 未配置")
    
    print(f"\n2. Client Secret:")
    if client_secret:
        masked_secret = f"{client_secret[:10]}...{client_secret[-5:]}" if len(client_secret) > 15 else client_secret
        print(f"   ✓ 已配置: {masked_secret}")
        print(f"   长度: {len(client_secret)} 字符")
        # 检查是否是默认值
        if client_secret.startswith("5158364605"):
            print("   ⚠️  注意：这是代码中的默认值，建议在 .env 文件中配置你自己的值")
    else:
        print("   ✗ 未配置")
    
    print(f"\n3. Redirect URI:")
    print(f"   {redirect_uri}")
    
    print(f"\n4. Bot Token:")
    if bot_token:
        print(f"   ✓ 已配置: {bot_token[:10]}...{bot_token[-5:] if len(bot_token) > 15 else bot_token}")
    else:
        print("   ✗ 未配置（可选）")
    
    print("\n" + "=" * 60)
    print("检查结果:")
    print("=" * 60)
    
    issues = []
    if not client_id:
        issues.append("❌ DISCORD_CLIENT_ID 未配置")
    elif len(client_id) < 10:
        issues.append("⚠️  DISCORD_CLIENT_ID 长度异常（通常应该是 18-19 位数字）")
    
    if not client_secret:
        issues.append("❌ DISCORD_CLIENT_SECRET 未配置")
    elif len(client_secret) < 20:
        issues.append("⚠️  DISCORD_CLIENT_SECRET 长度异常（通常应该是 32 字符）")
    
    if not redirect_uri.startswith("http"):
        issues.append("⚠️  Redirect URI 格式可能不正确")
    
    if issues:
        print("\n发现以下问题：")
        for issue in issues:
            print(f"  {issue}")
        print("\n请检查 .env 文件配置，或访问 Discord 开发者后台：")
        print("  https://discord.com/developers/applications")
    else:
        print("\n✅ 配置看起来正常！")
        
        # 检查是否使用了默认值
        if client_id == "1458283794338549877" or client_secret.startswith("5158364605"):
            print("\n⚠️  重要提示：")
            print("  你正在使用代码中的默认值。如果这些值不是你的，请：")
            print("  1. 在项目根目录创建 .env 文件")
            print("  2. 添加以下内容：")
            print("     DISCORD_CLIENT_ID=你的客户端ID")
            print("     DISCORD_CLIENT_SECRET=你的客户端密钥")
            print("  3. 在 Discord 开发者后台获取正确的值：")
            print("     https://discord.com/developers/applications")
        
        print("\n如果仍然遇到 'invalid_client' 错误，请确认：")
        print("1. Client ID 和 Client Secret 来自同一个 Discord 应用")
        print("2. 在 Discord 开发者后台的 OAuth2 页面已添加 Redirect URI")
        print("3. Redirect URI 与配置中的完全一致: " + redirect_uri)
        print("4. Client Secret 没有过期（如果重置过，需要使用新的值）")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    check_discord_config()

