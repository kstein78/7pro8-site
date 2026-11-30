/* 7pro8.com — progressive enhancement only. Everything works without it. */
(function () {
  "use strict";

  /* --- remembered language (30 Nov 2026) ----------------------------------
     A language picked in the switcher is kept for a year: the site root then
     opens in it (Caddy reads the cookie; templates/root.html as a fallback).
     A preference the visitor set, not tracking: one value, this site only.  */
  Array.prototype.forEach.call(document.querySelectorAll("[data-setlang]"), function (a) {
    a.addEventListener("click", function () {
      document.cookie = "p8lang=" + a.getAttribute("data-setlang") +
        "; Max-Age=31536000; Path=/; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");
    });
  });

  /* --- mobile navigation ------------------------------------------------ */
  var toggle = document.querySelector(".navtoggle");
  var nav = document.getElementById("primary-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* --- electrochromic glass demonstration -------------------------------
     The product's signature behaviour, shown rather than described. The
     switch is user-triggered; nothing animates on its own.                */
  var glass = document.querySelector("[data-glass]");
  if (glass) {
    var button = glass.querySelector("[data-glass-toggle]");
    var label = glass.querySelector("[data-glass-label]");
    if (button && label) {
      button.addEventListener("click", function () {
        var opaque = glass.classList.toggle("is-opaque");
        button.setAttribute("aria-pressed", opaque ? "true" : "false");
        label.textContent = opaque
          ? label.getAttribute("data-on")
          : label.getAttribute("data-off");
      });
    }
  }

  /* --- enquiry form ------------------------------------------------------
     Posts to the endpoint configured in content/site.json. If JavaScript or
     the endpoint is unavailable the form still submits normally and the
     mailto fallback below it stays visible.                               */
  var form = document.querySelector("[data-form]");

  /* No form backend yet: the action is a mailto: link. Instead of the
     browser's raw text/plain post, open the visitor's mail program with the
     enquiry written out as a readable message.                            */
  if (form && form.getAttribute("action").indexOf("mailto:") === 0) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var trap = form.querySelector('[name="_gotcha"]');
      if (trap && trap.value) {
        return;
      }
      var lines = [];
      var seen = {};
      Array.prototype.forEach.call(form.elements, function (el) {
        if (!el.name || el.name.charAt(0) === "_" || el.name === "consent" || seen[el.name]) {
          return;
        }
        var label, value;
        if (el.type === "checkbox") {
          seen[el.name] = true;
          var picked = form.querySelectorAll('[name="' + el.name + '"]:checked');
          value = Array.prototype.map.call(picked, function (c) { return c.value; }).join(", ");
          var set = el.closest("fieldset");
          label = set && set.querySelector("legend") ? set.querySelector("legend").textContent : el.name;
        } else {
          value = el.value;
          var l = el.id ? form.querySelector('label[for="' + el.id + '"]') : null;
          label = l ? l.textContent : el.name;
        }
        if (value && value.trim()) {
          label = label.trim();
          lines.push(label + (/[?:]$/.test(label) ? " " : ": ") + value.trim());
        }
      });
      window.location.href = form.getAttribute("action") +
        "&body=" + encodeURIComponent(lines.join("\n"));
    });
  } else if (form && window.fetch && form.getAttribute("action").indexOf("http") === 0) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var button = form.querySelector('button[type="submit"]');
      if (button) {
        button.disabled = true;
      }
      fetch(form.getAttribute("action"), {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" }
      })
        .then(function (response) {
          if (!response.ok) {
            throw new Error("bad status");
          }
          var done = document.createElement("p");
          done.className = "lead";
          done.textContent = form.getAttribute("data-sent") || "Thank you. We will reply within two working days.";
          form.classList.add("is-sent");
          form.insertBefore(done, form.firstChild);
        })
        .catch(function () {
          if (button) {
            button.disabled = false;
          }
          form.removeAttribute("data-form");
          form.submit();
        });
    });
  }
})();

/* Google Analytics, only with consent (30 Nov 2026).
   The page carries data-ga only when site.json has ga_id. Until the visitor
   presses "Allow" nothing is requested from Google. The choice lives in the
   cookie p8consent (granted|denied, 6 months). "Cookie settings" in the
   footer reopens the banner; declining after allowing deletes the _ga cookies. */
(function () {
  var id = document.body.getAttribute("data-ga");
  var box = document.getElementById("consent");
  if (!id || !box) return;
  var secure = location.protocol === "https:" ? "; Secure" : "";
  function choice() {
    var m = document.cookie.match(/(?:^|;\s*)p8consent=(granted|denied)/);
    return m && m[1];
  }
  function remember(v) {
    document.cookie = "p8consent=" + v + "; Max-Age=15552000; Path=/; SameSite=Lax" + secure;
  }
  function load() {
    if (window.__p8ga) return;
    window.__p8ga = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(s);
  }
  function forget() {
    var host = location.hostname, apex = host.replace(/^www\./, "");
    document.cookie.split(";").forEach(function (c) {
      var n = c.split("=")[0].trim();
      if (!/^_ga/.test(n)) return;
      ["", "; Domain=" + host, "; Domain=." + apex].forEach(function (d) {
        document.cookie = n + "=; Max-Age=0; Path=/" + d;
      });
    });
  }
  var c = choice();
  if (c === "granted") load();
  else if (!c) box.hidden = false;
  box.addEventListener("click", function (e) {
    var b = e.target.closest("[data-consent]");
    if (!b) return;
    var v = b.getAttribute("data-consent"), was = choice();
    remember(v);
    box.hidden = true;
    if (v === "granted") load();
    else if (was === "granted") { forget(); location.reload(); }
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest("[data-cookie-settings]")) return;
    e.preventDefault();
    box.hidden = false;
    var first = box.querySelector("button");
    if (first) first.focus();
  });
})();
