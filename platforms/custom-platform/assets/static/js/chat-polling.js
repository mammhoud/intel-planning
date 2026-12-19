/* Chat cursor-based polling (PL-140).
 *
 * Replaces full-thread polling with a cursor-based incremental fetch.
 * The server returns only messages newer than the last known message ID.
 * This avoids re-rendering the whole thread on every poll.
 */
(function () {
  "use strict";

  var container = document.getElementById("chat-messages");
  if (!container) return;

  var pollUrl = container.getAttribute("data-chat-poll-url");
  var interval = parseInt(container.getAttribute("data-chat-poll-interval") || "12000", 10);
  if (!pollUrl) return;

  var lastId = 0;

  function getLastMessageId() {
    var items = container.querySelectorAll(".chat-message[data-message-id]");
    if (!items.length) return 0;
    var last = items[items.length - 1];
    return parseInt(last.getAttribute("data-message-id"), 10) || 0;
  }

  function poll() {
    var url = pollUrl + "?since=" + lastId;
    fetch(url, {
      method: "GET",
      credentials: "include",
      headers: { "HX-Request": "true", Accept: "text/html" },
    })
      .then(function (response) {
        if (!response.ok) throw new Error("Poll failed (" + response.status + ")");
        return response.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, "text/html");
        var newItems = doc.querySelectorAll(".chat-message[data-message-id]");
        if (newItems.length) {
          var frag = document.createDocumentFragment();
          newItems.forEach(function (item) {
            var clone = item.cloneNode(true);
            frag.appendChild(clone);
            var id = parseInt(item.getAttribute("data-message-id"), 10);
            if (id > lastId) lastId = id;
          });
          container.appendChild(frag);
        }
      })
      .catch(function () {
        // Swallow poll errors; the next interval will retry.
      });
  }

  // Initial capture of the last message ID from the server-rendered list.
  lastId = getLastMessageId();

  // Start the polling loop.
  setInterval(poll, interval);
})();