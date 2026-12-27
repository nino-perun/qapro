// QAPro page script (UX-060). One small script serves every page. No inline script exists (UX-061).
"use strict";

(function () {
  const csrfMeta = document.querySelector('meta[name="qapro-csrf"]');
  const csrf = csrfMeta ? csrfMeta.getAttribute("content") : "";

  // A refusal of a fetch arrives as JSON with a sentence in detail (UX-062).
  // A 401 sends the browser to the sign-in, unless toSignIn is false: sign-out never turns into a sign-in.
  async function post(url, body, toSignIn) {
    const response = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "X-QAPRO-CSRF": csrf,
      },
      body: JSON.stringify(body || {}),
    });
    let data = {};
    try {
      data = await response.json();
    } catch (e) {
      data = {};
    }
    if (response.status === 401 && toSignIn !== false) {
      window.location.assign("/auth/login?next=" + encodeURIComponent(window.location.pathname + window.location.search));
      throw new Error("signed out");
    }
    if (!response.ok) {
      throw new Error(typeof data.detail === "string" ? data.detail : "The request did not work. Try again.");
    }
    return data;
  }

  // Toasts.
  const toasts = document.querySelector("[data-qa-toasts]");
  function toast(text, kind) {
    if (!toasts) return;
    const el = document.createElement("div");
    el.className = "qa-toast" + (kind === "success" ? " success" : "");
    el.textContent = text;
    toasts.appendChild(el);
    window.setTimeout(function () { el.remove(); }, 6000);
  }

  // The confirmation dialog: never window.confirm.
  const dialog = document.querySelector("[data-qa-dialog]");
  function confirmAction(text, okLabel) {
    return new Promise(function (resolve) {
      if (!dialog || typeof dialog.showModal !== "function") {
        resolve(false);
        return;
      }
      dialog.querySelector("[data-qa-dialog-text]").textContent = text;
      const ok = dialog.querySelector("[data-qa-dialog-ok]");
      const cancel = dialog.querySelector("[data-qa-dialog-cancel]");
      ok.textContent = okLabel || "Confirm";
      function done(value) {
        ok.removeEventListener("click", onOk);
        cancel.removeEventListener("click", onCancel);
        dialog.removeEventListener("cancel", onCancel);
        if (dialog.open) dialog.close();
        resolve(value);
      }
      function onOk() { done(true); }
      function onCancel() { done(false); }
      ok.addEventListener("click", onOk);
      cancel.addEventListener("click", onCancel);
      dialog.addEventListener("cancel", onCancel);
      dialog.showModal();
      cancel.focus();
    });
  }

  // Buttons that post: data-qa-post, with an optional data-qa-confirm.
  document.addEventListener("click", async function (event) {
    const target = event.target instanceof Element ? event.target.closest("[data-qa-post]") : null;
    if (!target) return;
    event.preventDefault();
    const question = target.getAttribute("data-qa-confirm");
    if (question && !(await confirmAction(question, target.getAttribute("data-qa-confirm-ok")))) return;
    target.setAttribute("disabled", "");
    try {
      const data = await post(target.getAttribute("data-qa-post"));
      if (data.detail) toast(data.detail, "success");
      window.setTimeout(function () { window.location.reload(); }, 800);
    } catch (e) {
      target.removeAttribute("disabled");
      if (e.message !== "signed out") toast(e.message);
    }
  });

  // Sign out.
  const signOut = document.querySelector("[data-qa-sign-out]");
  if (signOut) {
    signOut.addEventListener("click", async function () {
      signOut.setAttribute("disabled", "");
      try {
        const data = await post("/auth/logout", {}, false);
        window.location.assign(data.redirect || "/");
      } catch (e) {
        signOut.removeAttribute("disabled");
        toast(e.message);
      }
    });
  }

  // The menu of the top bar on a narrow screen.
  const menu = document.querySelector("[data-qa-menu]");
  if (menu) {
    const links = document.getElementById(menu.getAttribute("aria-controls"));
    menu.addEventListener("click", function () {
      const open = menu.getAttribute("aria-expanded") === "true";
      menu.setAttribute("aria-expanded", open ? "false" : "true");
      if (links) links.classList.toggle("open", !open);
    });
  }

  // The keep-alive ping on real use only, at most once a minute (IAM-023).
  if (csrf) {
    let last = Date.now();
    let sending = false;
    async function ping() {
      if (sending || Date.now() - last < 60000) return;
      sending = true;
      last = Date.now();
      try {
        await post("/auth/keepalive", {}, false);
      } catch (e) {
        // A failed ping changes nothing on the page; the next real use tries again.
      } finally {
        sending = false;
      }
    }
    ["pointermove", "keydown", "focus"].forEach(function (name) {
      window.addEventListener(name, ping, { passive: true });
    });
  }
})();
