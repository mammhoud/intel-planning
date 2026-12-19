/* Lesson video player + video-moment quiz progressive enhancement.
 * Panels are server-rendered (visible without JS); this script collapses
 * pause-triggered panels until their moment and opens them from markers or
 * HTML5 <video> timeupdate events.
 */
(function () {
  "use strict";

  var payloadNode = document.getElementById("lesson-quiz-data");
  if (!payloadNode) return;

  var payload = [];
  try {
    payload = JSON.parse(payloadNode.textContent || "[]");
  } catch (error) {
    return;
  }

  var video = document.getElementById("lesson-video");
  var opened = {};

  function panelFor(id) {
    return document.getElementById("quiz-panel-" + id);
  }

  function openQuiz(id) {
    var panel = panelFor(id);
    if (!panel) return;
    panel.classList.remove("is-awaiting");
    if (panel.dataset.autoPause === "true" && video && !video.paused) {
      video.pause();
    }
    opened[id] = true;
    var focusable = panel.querySelector("input, select, textarea, button");
    if (focusable) focusable.focus({ preventScroll: true });
  }

  function closeQuiz(id) {
    var panel = panelFor(id);
    if (!panel) return;
    if (panel.dataset.allowSkip === "false") return;
    panel.classList.add("is-awaiting");
  }

  payload.forEach(function (quiz) {
    var panel = panelFor(quiz.id);
    if (!panel) return;
    if (quiz.video_trigger === "pause" && Number(quiz.video_moment_seconds) > 0) {
      panel.classList.add("is-awaiting");
    }
  });

  document.addEventListener("click", function (event) {
    var marker = event.target.closest("[data-quiz-marker]");
    if (marker) {
      openQuiz(marker.getAttribute("data-quiz-marker"));
      return;
    }
    var skip = event.target.closest("[data-quiz-skip]");
    if (skip) {
      event.preventDefault();
      closeQuiz(skip.getAttribute("data-quiz-skip"));
    }
  });

  if (video) {
    video.addEventListener("timeupdate", function () {
      var current = video.currentTime || 0;
      payload.forEach(function (quiz) {
        if (opened[quiz.id]) return;
        var moment = Number(quiz.video_moment_seconds) || 0;
        if (quiz.video_trigger === "end") {
          if (video.duration && current >= video.duration - 0.25) openQuiz(quiz.id);
          return;
        }
        if (quiz.video_trigger === "pause" && moment > 0 && current >= moment) {
          openQuiz(quiz.id);
        }
      });
    });
    video.addEventListener("ended", function () {
      payload.forEach(function (quiz) {
        if (quiz.video_trigger === "end" && !opened[quiz.id]) openQuiz(quiz.id);
      });
    });
  }
})();