// Learning catalog interactivity — merged from Operit LMS (PL-007).
// Handles course search/filter debounce, wishlist toggle HTMX, and payment init.

(function () {
  "use strict";

  // ── Debounced course search ────────────────────────────────
  function setupSearchDebounce(inputSelector, resultsSelector, delayMs = 300) {
    const input = document.querySelector(inputSelector);
    if (!input) return;

    let timer = null;
    input.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        const url = new URL(window.location.href);
        url.searchParams.set("q", input.value);
        url.searchParams.set("page", "1");
        window.history.pushState({}, "", url);
        // Trigger HTMX reload if the results container has hx-get
        const results = document.querySelector(resultsSelector);
        if (results && results.hasAttribute("hx-get")) {
          results.setAttribute("hx-get", url.toString());
          results.setAttribute("hx-trigger", "load delay:1s");
        }
      }, delayMs);
    });
  }

  // ── Wishlist toggle via HTMX ──────────────────────────────
  function setupWishlistToggles() {
    document.querySelectorAll("[data-wishlist-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        const slug = btn.dataset.wishlistToggle;
        const courseSlug = btn.dataset.courseSlug || slug;
        const hxPost = btn.dataset.hxPost || `/learning/course/${courseSlug}/wishlist/`;

        htmx.ajax("POST", hxPost, {
          target: btn,
          swap: "outerHTML",
        });
      });
    });
  }

  // ── Payment initialize ────────────────────────────────────
  function setupPaymentInit() {
    document.querySelectorAll("[data-payment-init]").forEach(function (btn) {
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        const enrollmentId = btn.dataset.paymentInit;
        const provider = document.querySelector(
          'input[name="provider"]:checked'
        )?.value || "stripe";

        fetch(`/learning/enrollment/${enrollmentId}/payment/init/`, {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Requested-With": "XMLHttpRequest",
          },
          body: `provider=${encodeURIComponent(provider)}`,
        })
          .then((res) => res.json())
          .then((data) => {
            const resultEl = document.querySelector("#payment-result");
            if (resultEl) {
              if (data.success) {
                resultEl.innerHTML = `
                  <div class="learning-badge--live">Payment initialized</div>
                  <p>Transaction: ${data.transaction_id}</p>
                  <p>Provider: ${data.provider}</p>
                  <p>Amount: ${data.amount} ${data.currency}</p>
                `;
              } else {
                resultEl.innerHTML = `
                  <div class="learning-badge--live" style="background:hsl(var(--op-error));color:hsl(var(--op-on-error))">Error</div>
                  <p>${data.error || "Payment initialization failed"}</p>
                `;
              }
            }
          })
          .catch((err) => {
            console.error("Payment init failed:", err);
          });
      });
    });
  }

  // ── Init on load ─────────────────────────────────────────
  document.addEventListener("DOMContentLoaded", function () {
    setupSearchDebounce('[name="q"]', '[hx-get]');
    setupWishlistToggles();
    setupPaymentInit();
  });
})();
