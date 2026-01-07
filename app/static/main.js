async function jsonRequest(url, options = {}) {
  const opts = {
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    ...options,
  };
  const res = await fetch(url, opts);
  let data;
  try {
    data = await res.json();
  } catch {
    data = await res.text();
  }
  if (!res.ok) {
    throw new Error(typeof data === "string" ? data : JSON.stringify(data));
  }
  return data;
}

function bind(id, handler) {
  const el = document.getElementById(id);
  if (el) {
    el.addEventListener("click", handler);
  }
}

function setResult(id, data) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
}

document.addEventListener("DOMContentLoaded", () => {
  // === Tab Switching Logic ===
  const tabLinks = document.querySelectorAll(".tab-link");
  const tabContents = document.querySelectorAll(".tab-content");

  tabLinks.forEach((link) => {
    link.addEventListener("click", () => {
      const targetTab = link.getAttribute("data-tab");

      // Update active link
      tabLinks.forEach((l) => l.classList.remove("active"));
      link.classList.add("active");

      // Update active content
      tabContents.forEach((content) => {
        content.classList.remove("active");
        if (content.id === targetTab) {
          content.classList.add("active");
        }
      });
    });
  });

  // === Chat Logic ===
  let currentChatId = null;
  let currentChatType = null; // 'channel' or 'dm'
  let currentReplyId = null;

  // 从 localStorage 加载已知的私信对话
  let knownDms = [];
  try {
    const saved = localStorage.getItem("discord_known_dms");
    if (saved) knownDms = JSON.parse(saved);
  } catch (e) {
    console.warn("无法从 localStorage 加载私信列表", e);
  }

  function setChatTitle(title) {
    const el = document.getElementById("chatTitle");
    if (el) el.textContent = title;
  }

  function renderSidebarItem(id, name, type, icon = "") {
    const item = document.createElement("div");
    item.className = "sidebar-item";
    item.textContent = `${icon} ${name}`;
    item.onclick = () => selectChat(id, name, type);
    return item;
  }

  async function selectChat(id, name, type) {
    currentChatId = id;
    currentChatType = type;
    setChatTitle(`${type === "dm" ? "👤" : " #"} ${name}`);
    await loadChatMessages();
  }

  function resetChatView() {
    currentChatId = null;
    currentChatType = null;
    setChatTitle("请选择一个频道或私信");
    document.getElementById("chatHistory").innerHTML = '<div class="hint" style="text-align: center; margin-top: 50px;">选择一个对话以查看消息</div>';
    cancelChatReply();
  }

  async function loadChatMessages() {
    if (!currentChatId) return;
    const historyEl = document.getElementById("chatHistory");
    historyEl.innerHTML = '<div class="hint" style="text-align: center;">加载中...</div>';

    try {
      const endpoint = currentChatType === "dm"
        ? `/api/discord/dm/channels/${encodeURIComponent(currentChatId)}/messages`
        : `/api/discord/channels/${encodeURIComponent(currentChatId)}/messages`;

      const messages = await jsonRequest(endpoint);

      historyEl.innerHTML = "";
      if (messages.length === 0) {
        historyEl.innerHTML = '<div class="hint" style="text-align: center;">暂无消息</div>';
        return;
      }

      messages.reverse().forEach(msg => {
        const bubble = document.createElement("div");
        bubble.className = `message-bubble ${msg.author.bot ? "" : "me"}`;

        bubble.innerHTML = `
          <div class="message-info">${msg.author.username} • ${new Date(msg.timestamp).toLocaleString()}</div>
          <div>${msg.content}</div>
        `;

        bubble.onclick = () => {
          currentReplyId = msg.id;
          const preview = document.getElementById("chatReplyPreview");
          const previewText = document.getElementById("chatReplyText");
          preview.style.display = "flex";
          previewText.textContent = `回复: ${msg.content.substring(0, 20)}...`;
        };

        historyEl.appendChild(bubble);
      });

      historyEl.scrollTop = historyEl.scrollHeight;
    } catch (e) {
      let msg = e.message;
      if (msg.includes("50001")) {
        msg = "Discord 错误 50001: 访问被拒绝。请确保：\n1. Bot 已被邀请到该服务器。\n2. Bot 拥有 '查看频道' 和 '读取消息历史' 权限。\n3. 在开发者后台开启了 'Message Content Intent'。";
      }
      historyEl.innerHTML = `<div class="hint" style="color: #ef4444; white-space: pre-wrap; padding: 20px; border: 1px solid #ef4444; border-radius: 8px;">${msg}</div>`;
    }
  }

  window.cancelChatReply = function () {
    currentReplyId = null;
    document.getElementById("chatReplyPreview").style.display = "none";
  };

  // Chat Load Guilds
  bind("chatLoadGuildsBtn", async () => {
    resetChatView();
    try {
      const guilds = await jsonRequest("/api/discord/guilds");
      const list = document.getElementById("chatSidebarList");
      list.innerHTML = "";
      guilds.forEach(guild => {
        const item = document.createElement("div");
        item.className = "sidebar-item";
        item.style.fontWeight = "bold";
        item.style.color = "#4f46e5";
        item.textContent = `🏰 ${guild.name}`;
        item.onclick = async () => {
          const channels = await jsonRequest(`/api/discord/guilds/${encodeURIComponent(guild.id)}/channels`);
          list.innerHTML = "";
          const back = document.createElement("div");
          back.className = "sidebar-item";
          back.textContent = "⬅ 返回服务列表";
          back.onclick = () => document.getElementById("chatLoadGuildsBtn").click();
          list.appendChild(back);

          channels.filter(c => c.type === 0).forEach(ch => {
            list.appendChild(renderSidebarItem(ch.id, ch.name, "channel", "#"));
          });
        };
        list.appendChild(item);
      });
    } catch (e) {
      alert("加载服务器失败: " + e.message);
    }
  });

  // Chat Load DMs
  bind("chatLoadDmsBtn", async () => {
    resetChatView();
    const list = document.getElementById("chatSidebarList");
    list.innerHTML = '<div class="hint">加载中...</div>';
    try {
      let dms = await jsonRequest("/api/discord/dm/channels");

      // 合并手动创建的 DM
      knownDms.forEach(kd => {
        if (!dms.find(d => d.id === kd.id)) dms.push(kd);
      });

      list.innerHTML = "";
      if (dms.length === 0) {
        list.innerHTML = '<div class="hint" style="padding: 10px; color: #fbbf24;">注意：由于 Discord 限制，Bot 无法直接获取所有私聊列表。请在“Discord 设置”中使用“用户 ID”手动创建私聊对话。</div>';
        return;
      }
      dms.forEach(dm => {
        const name = dm.recipients ? dm.recipients.map(r => r.username).join(", ") : "私聊频道";
        list.appendChild(renderSidebarItem(dm.id, name, "dm", "👤"));
      });
    } catch (e) {
      list.innerHTML = "";
      // 即使 API 报错，也要显示已知的 DM
      if (knownDms.length > 0) {
        knownDms.forEach(dm => {
          const name = dm.recipients ? dm.recipients.map(r => r.username).join(", ") : "私聊频道";
          list.appendChild(renderSidebarItem(dm.id, name, "dm", "👤"));
        });
      }

      let msg = e.message;
      if (msg.includes("50001")) {
        msg = "Bot 暂无权限列出完整私聊频道列表。";
        const hint = document.createElement("div");
        hint.className = "hint";
        hint.style.padding = "10px";
        hint.style.color = "#fbbf24";
        hint.textContent = "注意：由于 Discord 限制，Bot 无法直接获取所有私聊列表。您手动创建过的对话会显示在上方。";
        list.appendChild(hint);
      } else {
        const err = document.createElement("div");
        err.className = "hint";
        err.style.color = "#ef4444";
        err.textContent = msg;
        list.appendChild(err);
      }
    }
  });

  // Chat Send
  bind("chatSendBtn", async () => {
    const content = document.getElementById("chatInput").value;
    if (!currentChatId || !content) return;

    try {
      const endpoint = currentChatType === "dm"
        ? `/api/discord/dm/channels/${encodeURIComponent(currentChatId)}/messages`
        : `/api/discord/channels/${encodeURIComponent(currentChatId)}/messages`;

      const body = { content };
      if (currentReplyId) {
        body.reply_to_message_id = currentReplyId;
      }

      await jsonRequest(endpoint, {
        method: "POST",
        body: JSON.stringify(body)
      });

      document.getElementById("chatInput").value = "";
      cancelChatReply();
      await loadChatMessages();
    } catch (e) {
      alert("发送失败: " + e.message);
    }
  });

  // Instagram 登出
  bind("logoutBtn", async () => {
    try {
      await jsonRequest("/auth/logout", { method: "POST" });
      window.location.reload();
    } catch (e) {
      alert("登出失败: " + e.message);
    }
  });

  // Discord 登出
  bind("discordLogoutBtn", async () => {
    try {
      await jsonRequest("/auth/discord/logout", { method: "POST" });
      window.location.reload();
    } catch (e) {
      alert("Discord 登出失败: " + e.message);
    }
  });

  // 媒体列表
  bind("loadMediaBtn", async () => {
    try {
      const data = await jsonRequest("/api/media");
      setResult("mediaResult", data);
    } catch (e) {
      setResult("mediaResult", "错误: " + e.message);
    }
  });

  // 发布媒体
  bind("publishBtn", async () => {
    const mediaType = document.getElementById("mediaType").value;
    const imageUrl = document.getElementById("imageUrl").value;
    const videoUrl = document.getElementById("videoUrl").value;
    const caption = document.getElementById("caption").value;
    try {
      const data = await jsonRequest("/api/media/publish", {
        method: "POST",
        body: JSON.stringify({ media_type: mediaType, image_url: imageUrl, video_url: videoUrl, caption }),
      });
      setResult("publishResult", data);
    } catch (e) {
      setResult("publishResult", "错误: " + e.message);
    }
  });

  // 评论列表
  bind("loadCommentsBtn", async () => {
    const mediaId = document.getElementById("commentMediaId").value;
    if (!mediaId) {
      alert("请输入媒体 ID");
      return;
    }
    try {
      const data = await jsonRequest(`/api/comments/${encodeURIComponent(mediaId)}`);
      setResult("commentsResult", data);
    } catch (e) {
      setResult("commentsResult", "错误: " + e.message);
    }
  });

  // 回复评论（对媒体发表评论）
  bind("replyBtn", async () => {
    const mediaId = document.getElementById("commentMediaId").value;
    const message = document.getElementById("replyText").value;
    if (!mediaId || !message) {
      alert("请填写媒体 ID 和回复内容");
      return;
    }
    try {
      const data = await jsonRequest(`/api/comments/${encodeURIComponent(mediaId)}/reply`, {
        method: "POST",
        body: JSON.stringify({ message }),
      });
      setResult("commentActionResult", data);
    } catch (e) {
      setResult("commentActionResult", "错误: " + e.message);
    }
  });

  // 隐藏 / 显示 / 删除 评论
  bind("hideCommentBtn", async () => {
    const commentId = document.getElementById("commentId").value;
    if (!commentId) {
      alert("请输入评论 ID");
      return;
    }
    try {
      const data = await jsonRequest(`/api/comments/${encodeURIComponent(commentId)}/hide`, {
        method: "POST",
        body: JSON.stringify({ hide: true }),
      });
      setResult("commentActionResult", data);
    } catch (e) {
      setResult("commentActionResult", "错误: " + e.message);
    }
  });

  bind("showCommentBtn", async () => {
    const commentId = document.getElementById("commentId").value;
    if (!commentId) {
      alert("请输入评论 ID");
      return;
    }
    try {
      const data = await jsonRequest(`/api/comments/${encodeURIComponent(commentId)}/hide`, {
        method: "POST",
        body: JSON.stringify({ hide: false }),
      });
      setResult("commentActionResult", data);
    } catch (e) {
      setResult("commentActionResult", "错误: " + e.message);
    }
  });

  bind("deleteCommentBtn", async () => {
    const commentId = document.getElementById("commentId").value;
    if (!commentId) {
      alert("请输入评论 ID");
      return;
    }
    try {
      const data = await jsonRequest(`/api/comments/${encodeURIComponent(commentId)}`, {
        method: "DELETE",
      });
      setResult("commentActionResult", data);
    } catch (e) {
      setResult("commentActionResult", "错误: " + e.message);
    }
  });

  // 洞察
  bind("insightsBtn", async () => {
    const mediaId = document.getElementById("insMediaId").value;
    const metric = document.getElementById("insMetric").value;
    if (!mediaId || !metric) {
      alert("请输入媒体 ID 和指标");
      return;
    }
    try {
      const data = await jsonRequest(
        `/api/insights/${encodeURIComponent(mediaId)}?metric=${encodeURIComponent(metric)}`
      );
      setResult("insightsResult", data);
    } catch (e) {
      setResult("insightsResult", "错误: " + e.message);
    }
  });

  // 提及
  bind("mentionsBtn", async () => {
    try {
      const data = await jsonRequest("/api/mentions");
      setResult("mentionsResult", data);
    } catch (e) {
      setResult("mentionsResult", "错误: " + e.message);
    }
  });

  // 消息占位
  bind("sendMsgBtn", async () => {
    const recipient = document.getElementById("msgRecipient").value;
    const message = document.getElementById("msgText").value;
    if (!recipient || !message) {
      alert("请输入收件人 ID 和消息内容");
      return;
    }
    try {
      const data = await jsonRequest("/api/messages/send", {
        method: "POST",
        body: JSON.stringify({ recipient, message }),
      });
      setResult("msgResult", data);
    } catch (e) {
      setResult("msgResult", "错误: " + e.message);
    }
  });

  // Discord 用户信息
  bind("loadDiscordInfoBtn", async () => {
    try {
      const data = await jsonRequest("/api/discord/me");
      setResult("discordInfoResult", data);
    } catch (e) {
      setResult("discordInfoResult", "错误: " + e.message);
    }
  });

  // === Discord Bot API ===
  // 加载服务器列表
  bind("loadGuildsBtn", async () => {
    try {
      const data = await jsonRequest("/api/discord/guilds");
      setResult("guildsResult", data);
    } catch (e) {
      setResult("guildsResult", "错误: " + e.message);
    }
  });

  // 加载频道列表
  bind("loadChannelsBtn", async () => {
    const guildId = document.getElementById("guildId").value;
    if (!guildId) {
      alert("请输入服务器 ID");
      return;
    }
    try {
      const data = await jsonRequest(`/api/discord/guilds/${encodeURIComponent(guildId)}/channels`);
      setResult("channelsResult", data);
    } catch (e) {
      setResult("channelsResult", "错误: " + e.message);
    }
  });

  // 加载频道消息
  bind("loadChannelMessagesBtn", async () => {
    const channelId = document.getElementById("channelIdDebug").value;
    if (!channelId) {
      alert("请输入频道 ID");
      return;
    }
    try {
      const data = await jsonRequest(
        `/api/discord/channels/${encodeURIComponent(channelId)}/messages?limit=50`
      );
      setResult("channelMessagesResult", data);
    } catch (e) {
      setResult("channelMessagesResult", "错误: " + e.message);
    }
  });

  // 创建私信并跳转
  bind("createDmBtn", async () => {
    const userId = document.getElementById("dmUserId").value;
    if (!userId) {
      alert("请输入用户 ID");
      return;
    }
    try {
      const dm = await jsonRequest("/api/discord/dm/create", {
        method: "POST",
        body: JSON.stringify({ user_id: userId }),
      });

      // 添加到持久化列表
      if (!knownDms.find(d => d.id === dm.id)) {
        knownDms.push(dm);
        localStorage.setItem("discord_known_dms", JSON.stringify(knownDms));
      }

      alert("私信频道已创建/获取！正在跳转到消息管理...");
      // 跳转到消息管理选项卡
      document.querySelector('[data-tab="messageTab"]').click();
      // 加载该私信对话
      const name = dm.recipients ? dm.recipients.map(r => r.username).join(", ") : "私聊频道";
      selectChat(dm.id, name, "dm");
    } catch (e) {
      alert("创建私信失败: " + e.message);
    }
  });
});
