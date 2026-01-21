## Instagram 管理后台 Demo（Python + FastAPI）

使用 Python（FastAPI）封装 Instagram Graph API 能力，并提供一个简单的前端页面，实现：

- **评论管理**：获取、回复、隐藏/显示、删除评论  
- **内容发布**：发布图片/视频媒体，查看媒体列表  
- **媒体洞察**：查询媒体指标（如 impressions、reach、engagement 等）  
- **提及**：获取被 @ 提及的媒体  
- **消息**：预留 IG 消息发送接口（需要在 Facebook 开发者后台启用 IG Messaging / Webhook）
- **Discord 登录**：支持 Discord OAuth2 登录，可查看 Discord 用户信息

### 一、环境准备

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 在项目根目录创建 `.env` 文件，填入你在 Facebook 开发者后台创建的应用信息：

```bash
# Instagram / Facebook 配置
FB_APP_ID=你的应用ID
FB_APP_SECRET=你的应用密钥
FB_REDIRECT_URI=http://localhost:8000/auth/callback
SESSION_SECRET_KEY=随便一个复杂的随机串
IG_GRAPH_API_BASE=https://graph.facebook.com/v21.0

# Discord 配置（可选）
DISCORD_CLIENT_ID=你的Discord应用客户端ID
DISCORD_CLIENT_SECRET=你的Discord应用客户端密钥
DISCORD_REDIRECT_URI=http://localhost:8000/auth/discord/callback

# Discord Bot Token（用于消息管理功能）
DISCORD_BOT_TOKEN=你的Discord Bot Token
```

> 注意：
> - `FB_REDIRECT_URI` 需要在 Facebook 开发者后台的 OAuth 重定向 URL 中配置为同样的地址。
> - `DISCORD_REDIRECT_URI` 需要在 Discord 开发者后台的 OAuth2 重定向 URL 中配置为同样的地址。

3. 在 Facebook 开发者后台：

- 创建应用（类型建议：**业务** 或 **其他**，根据你的场景选择）  
- 关联 Instagram Business / Creator 账号与 Facebook 页面  
- 开启并申请以下权限（视你的业务需要）：  
  - `instagram_basic`  
  - `instagram_content_publish`  
  - `instagram_manage_insights`  
  - `instagram_manage_comments`  
  - `pages_show_list`  
  - `pages_read_engagement`  
  - 若使用消息：相关 IG Messaging / Webhook 权限  
- 在 **有效的 OAuth 重定向 URI** 中加入：`http://localhost:8000/auth/callback`

**Discord 配置（可选）：**

如果你需要使用 Discord 登录功能，需要在 Discord 开发者后台：

1. 访问 https://discord.com/developers/applications
2. 创建新应用或选择现有应用
3. 在 **OAuth2** 页面：
   - 复制 **Client ID** 和 **Client Secret** 到 `.env` 文件
   - 在 **Redirects** 中添加：`http://localhost:8000/auth/discord/callback`
   - 建议的 Scope：`identify`, `email`（可选：`guilds`, `connections`）

**Discord Bot 配置（用于消息管理功能）：**

要使用 Discord 消息管理功能（获取频道消息、私聊、发送消息），需要创建 Bot：

1. 在 Discord 开发者后台的应用页面，进入 **Bot** 标签
2. 点击 **Add Bot** 创建 Bot
3. 复制 **Token** 到 `.env` 文件的 `DISCORD_BOT_TOKEN`
4. 在 **Privileged Gateway Intents** 中启用需要的权限：
   - **MESSAGE CONTENT INTENT**（必需，用于读取消息内容）
   - **SERVER MEMBERS INTENT**（可选，用于获取服务器成员信息）
5. 将 Bot 邀请到你的服务器：
   - 在 **OAuth2** → **URL Generator** 中：
     - 选择 Scope：`bot`
     - 选择 Bot Permissions：`Read Messages`, `Send Messages`, `Read Message History` 等
   - 复制生成的 URL，在浏览器中打开并授权 Bot 加入服务器

### 二、运行项目

```bash
python main.py
```

然后在浏览器打开：`http://localhost:8000`

### 二.1、使用 Docker 运行（可选）

1. 确保在项目根目录准备好 `.env` 文件（内容同上）。

2. 直接使用 Docker 构建并运行：

```bash
docker build -t social-media-demo .
docker run --name social-media-demo \
  --env-file .env \
  -p 8000:8000 \
  social-media-demo
```

3. 或者使用 docker-compose（推荐）：

```bash
docker-compose up --build
```

容器启动后，同样访问：`http://localhost:8000`

### 三、功能说明

- **登录授权**  
  - **Instagram 登录**（两种方式）：
    - **旧方式：Facebook 登录** - 使用传统的 `instagram_*` scope
    - **新方式：Instagram Login** - 使用新的 `instagram_business_*` scope（推荐）
    - 点击右上角按钮，跳转到 Facebook 登录 + 权限授权页面  
    - 授权成功后，将通过 `/auth/callback` 回调，后端使用 `code` 获取 `access_token`，并通过 `/me/accounts` 找到绑定的 Instagram 账号 ID
  - **Discord 登录**：
    - 点击右上角"Discord 登录"按钮，跳转到 Discord OAuth2 授权页面
    - 授权成功后，可通过 `/api/discord/me` 获取 Discord 用户信息

- **评论管理**  
  - 接口：  
    - `GET /api/comments/{media_id}`  
    - `POST /api/comments/{media_id}/reply`  
    - `POST /api/comments/{comment_id}/hide`  
    - `DELETE /api/comments/{comment_id}`  

- **内容发布**  
  - 先创建媒体容器：`/{ig-user-id}/media`  
  - 再发布：`/{ig-user-id}/media_publish`  
  - 前端在“发布媒体”面板中填写图片/视频 URL 和文案即可调用 `/api/media/publish`

- **媒体洞察**  
  - 接口：`GET /api/insights/{media_id}?metric=impressions,reach,...`

- **提及**  
  - 接口：`GET /api/mentions` （底层使用 `/{ig-user-id}/mentioned_media`）

- **消息（占位）**  
  - 接口：`POST /api/messages/send`  
  - 由于 IG 私信能力需要额外的产品开通和 Webhook 配置，示例中仅抛出占位错误，供你根据官方文档实现真实逻辑。

- **Discord 用户信息**  
  - 接口：`GET /api/discord/me`  
  - 登录 Discord 后，可在前端"Discord 账号信息"面板查看用户信息

- **Discord Bot 消息管理**  
  - **服务器和频道**：
    - `GET /api/discord/guilds` - 获取 Bot 加入的服务器列表
    - `GET /api/discord/guilds/{guild_id}/channels` - 获取服务器的频道列表
    - `GET /api/discord/channels/{channel_id}` - 获取频道信息
  - **频道消息**：
    - `GET /api/discord/channels/{channel_id}/messages` - 获取频道消息
    - `POST /api/discord/channels/{channel_id}/messages` - 发送消息到频道（支持回复）
  - **私聊（DM）**：
    - `GET /api/discord/dm/channels` - 获取 Bot 的私聊频道列表
    - `POST /api/discord/dm/create` - 创建与指定用户的私聊频道
    - `GET /api/discord/dm/channels/{channel_id}/messages` - 获取私聊消息
    - `POST /api/discord/dm/channels/{channel_id}/messages` - 发送私聊消息（支持回复）

### 四、生产化建议

- 使用数据库（例如 PostgreSQL / MySQL）保存长期 `access_token` 与 `ig_user_id`  
- 对接 Webhook（订阅评论、消息事件），实现自动回复或工单系统  
- 增加权限校验、操作日志与更加细致的错误处理  
- 根据业务需求扩展更多 Graph API 能力（如 business_discovery、受众分析等）


