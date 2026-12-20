/* Chat WebSocket (P1: WebSocket upgrade).
 *
 * Replaces HTMX cursor-polling (PL-140) with a true real-time WebSocket
 * channel. When the WebSocket is unavailable (no Daphne/ASGI server in a
 * deployment), the page degrades to the existing cursor-based polling
 * (chat-polling.js) unchanged — both scripts can coexist; this one takes
 * precedence when the connection succeeds.
 *
 * Protocol (JSON over WebSocket):
 *   Client → Server:  { "type": "chat.message", "body": "..." }
 *   Client → Server:  { "type": "chat.read" }
 *   Server → Client:  { "type": "chat.message", "id", "body", "sender_id",
 *                         "sender_name", "created_at", "attachments": [...] }
 *   Server → Client:  { "type": "chat.read", "user_id": ... }
 *   Server → Client:  { "type": "chat.error", "error": "..." }
 */

(function () {
  "use strict";

  var container = document.getElementById("chat-messages");
  var form = document.getElementById("chat-composer");
  var badge = document.getElementById("chat-unread-badge");
  if (!container || !form) return;

  var pollUrl = container.getAttribute("data-chat-poll-url");
  var conversationPk = pollUrl
    ? pollUrl.match(/\/chat\/(\d+)\/messages\/since\//)[1]
    : null;
  var wsScheme = location.protocol === "https:" ? "wss:" : "ws:";
  var wsHost = location.host;
  var wsUrl = wsScheme + "//" + wsHost + "/ws/chat/" + conversationPk + "/";

  var lastId = 0;
  var ws = null;
  var reconnectTimer = null;
  var reconnectDelay = 1000;

  function getLastMessageId() {
    var items = container.querySelectorAll(".chat-message[data-message-id]");
    if (!items.length) return 0;
    var last = items[items.length - 1];
    return parseInt(last.getAttribute("data-message-id"), 10) || 0;
  }

  function appendMessage(message) {
    // Avoid duplicates: skip if already in the DOM.
    if (document.querySelector('[data-message-id="' + message.id + '"]')) {
      return;
    }
    var html = renderMessage(message);
    var frag = document.createRange().createContextualFragment(html);
    container.appendChild(frag);
    var id = parseInt(message.id, 10);
    if (id > lastId) lastId = id;
    container.scrollTop = container.scrollHeight;
  }

  function renderMessage(message) {
    var isMine = message.sender_id === window.__chatCurrentUserId;
    var cls = "chat-message" + (isMine ? " chat-message--mine" : "");
    var name = message.sender_name || "Someone";
    var time = message.created_at
      ? new Date(message.created_at).toLocaleString([], {
          hour: "2-digit",
          minute: "2-digit",
        })
      : "";
    var attachmentsHtml = "";
    if (message.attachments && message.attachments.length) {
      attachmentsHtml = '<ul class="chat-attachments">';
      message.attachments.forEach(function (a) {
        if (a.is_image) {
          attachmentsHtml +=
            '<li class="chat-attachment chat-attachment--image">' +
            '<img src="' +
            a.url +
            '" alt="' +
            (a.original_name || "image") +
            '" loading="lazy" />' +
            "</li>";
        } else {
          attachmentsHtml +=
            '<li class="chat-attachment">' +
            '<a href="' +
            a.url +
            '" download="' +
            (a.original_name || "file") +
            '">' +
            '<span class="chat-attachment__name">' +
            (a.original_name || "file") +
            "</span>" +
            "</a>" +
            "</li>";
        }
      });
      attachmentsHtml += "</ul>";
    }
    return (
      '<li class="' +
      cls +
      '" data-message-id="' +
      message.id +
      '">' +
      '<div class="chat-message__meta">' +
      "<strong>" +
      escapeHtml(name) +
      "</strong>" +
      (time ? ' <time>' + escapeHtml(time) + "</time>" : "") +
      "</div>" +
      (message.body
        ? '<p class="chat-message__body">' +
          escapeHtml(message.body).replace(/\n/g, "<br>") +
          "</p>"
        : "") +
      attachmentsHtml +
      "</li>"
    );
  }

  function escapeHtml(text) {
    var div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  function connect() {
    if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
      return;
    }
    ws = new WebSocket(wsUrl);

    ws.onopen = function () {
      reconnectDelay = 1000;
      if (badge) badge.textContent = "LIVE";
    };

    ws.onclose = function () {
      ws = null;
      if (badge) badge.textContent = "RECONNECTING…";
      scheduleReconnect();
    };

    ws.onerror = function () {
      ws.close();
    };

    ws.onmessage = function (event) {
      var data;
      try {
        data = JSON.parse(event.data);
      } catch (e) {
        return;
      }
      if (data.type === "chat.message") {
        appendMessage(data);
      } else if (data.type === "chat.read") {
        // Read receipt from another participant — optionally update UI.
        if (badge) badge.textContent = "ALL READ";
      } else if (data.type === "chat.error") {
        // Surface server errors non-fatally.
        var errNode = document.createElement("p");
        errNode.className = "chat-error";
        errNode.textContent = data.error || "Chat error";
        form.insertBefore(errNode, form.firstChild);
        setTimeout(function () {
          if (errNode.parentNode) errNode.parentNode.removeChild(errNode);
        }, 5000);
      }
    };
  }

  function scheduleReconnect() {
    if (reconnectTimer) clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(function () {
      connect();
    }, reconnectDelay);
    reconnectDelay = Math.min(reconnectDelay * 2, 30000);
  }

  function sendMessage(body) {
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      return Promise.reject(new Error("WebSocket not open"));
    }
    ws.send(JSON.stringify({ type: "chat.message", body: body }));
    return Promise.resolve();
  }

  function markRead() {
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      return;
    }
    ws.send(JSON.stringify({ type: "chat.read" }));
  }

  // ── Initialise ────────────────────────────────────────────────────────
  lastId = getLastMessageId();

  // Expose sender id for renderMessage (set inline by the page template).
  window.__chatCurrentUserId =
    window.__chatCurrentUserId ||
    container.dataset.currentUserId ||
    form.dataset.currentUserId ||
    0;

  connect();

  // Intercept the HTMX composer form: send via WebSocket instead of POST,
  // then let the server broadcast the message back to all clients.
  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var textarea = form.querySelector("textarea[name=body]");
    var body = textarea ? textarea.value : "";
    if (!body.trim()) return;
    sendMessage(body).then(function () {
      textarea.value = "";
    });
  });

  // Mark read when the conversation page gains focus.
  window.addEventListener("focus", markRead);

  // Fallback: if WebSocket never opens within 5s, start the HTMX poller.
  setTimeout(function () {
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      if (badge) badge.textContent = "POLLING";
      var script = document.createElement("script");
      script.src = "/static/js/chat-polling.js";
      script.defer = true;
      document.head.appendChild(script);
    }
  }, 5000);

  // Expose for external callers (e.g. attachment upload UI).
  window.__chatWebSocket = { sendMessage: sendMessage, url: wsUrl };
})();
