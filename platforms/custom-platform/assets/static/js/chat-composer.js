/* Chat composer enhancements (PL-135): drag-drop/file uploads + pending ids.
 *
 * Uploads happen before the message so one send carries both halves. The
 * server returns the attachment id, which is appended to a hidden field the
 * composer submits alongside the message body.
 */
(function () {
  "use strict";

  var form = document.getElementById("chat-composer");
  if (!form) return;

  var input = document.getElementById("chat-attachment-input");
  var list = document.getElementById("chat-attachment-list");
  if (!input || !list) return;

  var pending = document.createElement("div");
  pending.style.display = "none";
  form.insertBefore(pending, form.firstChild);

  function addHidden(id) {
    var field = document.createElement("input");
    field.type = "hidden";
    field.name = "attachments";
    field.value = id;
    field.dataset.attachmentId = id;
    pending.appendChild(field);
  }

  function removeAttachment(id) {
    var item = list.querySelector('[data-attachment-id="' + id + '"]');
    if (item) item.remove();
    var field = pending.querySelector('[data-attachment-id="' + id + '"]');
    if (field) field.remove();
  }

  function statusNode(text, isError) {
    var node = document.createElement("li");
    node.className = isError ? "chat-attachment chat-attachment--error" : "chat-attachment";
    node.textContent = text;
    return node;
  }

  function upload(file) {
    var data = new FormData();
    data.append("attachment", file);
    var node = statusNode("Uploading " + file.name + "…", false);
    list.appendChild(node);
    var uploadUrl = form
      .getAttribute("hx-post")
      .replace(/\/send\/$/, "/upload/");
    return fetch(uploadUrl, {
      method: "POST",
      body: data,
      credentials: "include",
      headers: { "HX-Request": "true", Accept: "text/html" },
    })
      .then(function (response) {
        if (!response.ok) throw new Error("Upload failed (" + response.status + ")");
        return response.text();
      })
      .then(function (html) {
        var doc = new DOMParser().parseFromString(html, "text/html");
        var rendered = doc.querySelector(".chat-attachment");
        list.replaceChild(rendered, node);
        var id = rendered.getAttribute("data-attachment-id");
        if (id) addHidden(id);
      })
      .catch(function () {
        list.replaceChild(statusNode("Could not upload " + file.name, true), node);
      });
  }

  var uploadUrl = form
    .getAttribute("hx-post")
    .replace(/\/send\/$/, "/upload/");

  input.addEventListener("change", function () {
    Array.prototype.forEach.call(input.files || [], function (file) {
      upload(file);
    });
    input.value = "";
  });

  list.addEventListener("click", function (event) {
    var trigger = event.target.closest("[data-remove-attachment]");
    if (!trigger) return;
    event.preventDefault();
    removeAttachment(trigger.getAttribute("data-remove-attachment"));
  });

  // Expose for the drag-and-drop zone below.
  window.__chatUpload = { upload: upload, url: uploadUrl };
})();