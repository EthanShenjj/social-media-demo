# Discord OAuth2 配置故障排除指南

## 错误：invalid_client

如果你遇到 "invalid_client" 错误，请按照以下步骤排查：

### 步骤 1：检查 .env 文件格式

确保 `.env` 文件格式正确：

```bash
# ✅ 正确格式
DISCORD_CLIENT_ID=1234567890123456789
DISCORD_CLIENT_SECRET=abcdefghijklmnopqrstuvwxyz123456

# ❌ 错误格式（不要这样）
DISCORD_CLIENT_ID="1234567890123456789"  # 不要有引号
DISCORD_CLIENT_ID = 1234567890123456789  # 不要有空格
DISCORD_CLIENT_ID=你的Discord应用客户端ID  # 不要使用占位符
```

### 步骤 2：获取正确的配置值

1. **访问 Discord 开发者后台**
   - 打开：https://discord.com/developers/applications
   - 登录你的 Discord 账号

2. **选择正确的应用**
   - 确保选择你要使用的应用
   - 如果还没有应用，点击 "New Application" 创建

3. **获取 Client ID**
   - 进入 **OAuth2** 页面
   - 在 **Client Information** 部分找到 **Client ID**
   - 复制这个 ID（应该是 18-19 位数字）

4. **获取或重置 Client Secret**
   - 在同一个 **OAuth2** 页面
   - 找到 **Client Secret**
   - 如果看不到，点击 **Reset Secret** 按钮
   - **重要**：Secret 只会显示一次，复制后保存好
   - 复制这个 Secret（应该是 32 字符的字符串）

### 步骤 3：更新 .env 文件

1. 打开项目根目录的 `.env` 文件
2. 更新以下两行：
   ```bash
   DISCORD_CLIENT_ID=你刚才复制的Client ID
   DISCORD_CLIENT_SECRET=你刚才复制的Client Secret
   ```
3. 确保：
   - 没有引号
   - 没有多余空格
   - 值完整（没有截断）

### 步骤 4：配置 Redirect URI

在 Discord 开发者后台的 **OAuth2** 页面：

1. 找到 **Redirects** 部分
2. 点击 **Add Redirect**
3. 添加：`http://localhost:8000/auth/discord/callback`
4. 点击 **Save Changes**

**重要**：Redirect URI 必须与 `.env` 文件中的 `DISCORD_REDIRECT_URI` 完全一致！

### 步骤 5：重启应用

更新 `.env` 文件后，重启你的应用：

```bash
# 停止当前运行的应用（Ctrl+C）
# 然后重新启动
python main.py
```

### 步骤 6：验证配置

运行配置检查脚本：

```bash
python3 check_config.py
```

应该看到：
- ✅ 配置看起来正常！
- 不再显示 "⚠️ 重要提示：你正在使用代码中的默认值"

## 常见问题

### Q: Client ID 和 Client Secret 必须来自同一个应用吗？
**A:** 是的！Client ID 和 Client Secret 必须来自同一个 Discord 应用。

### Q: Client Secret 可以重置吗？
**A:** 可以。在 OAuth2 页面点击 "Reset Secret" 即可。重置后，旧的 Secret 会失效，需要使用新的。

### Q: 为什么我复制了值还是报错？
**A:** 检查以下几点：
- 值是否完整（没有截断）
- 是否有隐藏字符或空格
- 是否使用了引号
- Client ID 和 Secret 是否来自同一个应用

### Q: 可以使用代码中的默认值吗？
**A:** 不建议。代码中的默认值可能是示例值，不是你的应用。请使用你自己的应用配置。

## 需要帮助？

如果按照以上步骤仍然无法解决，请检查：
1. Discord 应用状态是否正常（未被禁用）
2. 网络连接是否正常
3. `.env` 文件是否在项目根目录
4. 应用是否已重启以加载新的配置

