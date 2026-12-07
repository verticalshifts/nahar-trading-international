/* Nahar Trading International — site behaviour. No dependencies. */
(() => {
  "use strict";

  /* Contact details: fill these in before launch. Each one that is set appears in
     the contact lists and footer; `email` is where the enquiry form writes to and
     `whatsapp` turns the floating "Contact us" button into a WhatsApp link. */
  const SITE = {
    email: "",      // e.g. "sales@your-domain.com"
    phone: "",      // e.g. "+880 1XXX-XXXXXX"
    whatsapp: "",   // digits with country code, e.g. "8801XXXXXXXXX"
  };

  const root = document.documentElement;
  root.classList.add("js");
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const base = document.body.dataset.root || "";

  /* ---------- contact rows ---------- */
  const rows = [];
  if (SITE.phone) rows.push(["phone", `<a href="tel:${SITE.phone.replace(/[^+\d]/g, "")}">${SITE.phone}</a>`]);
  if (SITE.whatsapp) rows.push(["chat", `<a href="https://wa.me/${SITE.whatsapp.replace(/\D/g, "")}" target="_blank" rel="noopener">WhatsApp</a>`]);
  if (SITE.email) rows.push(["mail", `<a href="mailto:${SITE.email}">${SITE.email}</a>`]);
  $$("[data-contact-rows]").forEach((ul) => rows.forEach(([ic, html]) => {
    const li = document.createElement("li");
    li.innerHTML = `<svg class="icon" aria-hidden="true"><use href="#i-${ic}"/></svg><span>${html}</span>`;
    ul.appendChild(li);
  }));
  const fab = $("[data-fab]");
  if (fab && SITE.whatsapp) {
    fab.href = `https://wa.me/${SITE.whatsapp.replace(/\D/g, "")}`;
    fab.target = "_blank"; fab.rel = "noopener";
  }

  /* ---------- header ---------- */
  const header = $("[data-header]");
  const onScroll = () => header && header.classList.toggle("is-scrolled", scrollY > 8);
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const menuBtn = $("[data-menu]");
  const nav = $("[data-nav]");
  const setMenu = (open) => {
    if (!nav) return;
    nav.classList.toggle("is-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    root.classList.toggle("menu-open", open);
  };
  if (menuBtn) menuBtn.addEventListener("click", () => setMenu(!nav.classList.contains("is-open")));
  $$(".sub-toggle").forEach((b) => b.addEventListener("click", () => {
    const li = b.closest(".has-sub");
    const open = !li.classList.contains("is-open");
    li.classList.toggle("is-open", open);
    b.setAttribute("aria-expanded", String(open));
  }));
  addEventListener("resize", () => { if (innerWidth > 1080) setMenu(false); });

  /* ---------- search ---------- */
  let catalogue = [];
  try { catalogue = JSON.parse($("#catalogue-data").textContent); } catch { catalogue = []; }
  const overlay = $("[data-search]");
  const input = $("[data-search-input]");
  const results = $("[data-search-results]");
  let lastFocus = null;
  const renderResults = () => {
    const q = input.value.trim().toLowerCase();
    const words = q.split(/\s+/).filter(Boolean);
    const hits = (words.length ? catalogue.filter((p) => words.every((w) => `${p.n} ${p.c}`.toLowerCase().includes(w))) : catalogue).slice(0, 8);
    results.innerHTML = hits.length
      ? hits.map((p) => `<li><a href="${base}${p.u}"><img src="${base}${p.i}" alt="" loading="lazy"><span><b>${p.n}</b><small>${p.c}</small></span></a></li>`).join("")
      : `<li class="empty">No products match “${input.value.replace(/</g, "&lt;")}”. Try “sack”, “hessian” or “yarn”.</li>`;
  };
  const openSearch = () => {
    lastFocus = document.activeElement;
    overlay.hidden = false;
    root.classList.add("menu-open");
    renderResults();
    input.focus();
  };
  const closeSearch = () => {
    overlay.hidden = true;
    root.classList.remove("menu-open");
    if (lastFocus) lastFocus.focus();
  };
  $$("[data-search-open]").forEach((b) => b.addEventListener("click", openSearch));
  $$("[data-search-close]").forEach((b) => b.addEventListener("click", closeSearch));
  if (overlay) {
    overlay.addEventListener("click", (e) => { if (e.target === overlay) closeSearch(); });
    input.addEventListener("input", renderResults);
    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { const a = $("a", results); if (a) location.href = a.href; }
      if (e.key === "ArrowDown") { e.preventDefault(); const a = $("a", results); if (a) a.focus(); }
    });
    results.addEventListener("keydown", (e) => {
      const links = $$("a", results); const i = links.indexOf(document.activeElement);
      if (e.key === "ArrowDown" && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); (i > 0 ? links[i - 1] : input).focus(); }
    });
  }
  addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (overlay && !overlay.hidden) closeSearch();
      else if (nav && nav.classList.contains("is-open")) { setMenu(false); menuBtn.focus(); }
    }
    if (e.key === "/" && overlay && overlay.hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      e.preventDefault(); openSearch();
    }
  });

  /* ---------- hero slideshow ---------- */
  const slides = $$(".hero-slide");
  if (slides.length > 1 && !reduce) {
    let n = 0;
    let timer = setInterval(next, 6500);
    function next() {
      slides[n].classList.remove("is-on");
      n = (n + 1) % slides.length;
      slides[n].classList.add("is-on");
    }
    document.addEventListener("visibilitychange", () => {
      clearInterval(timer);
      if (!document.hidden) timer = setInterval(next, 6500);
    });
  }

  /* ---------- category carousel ---------- */
  const track = $("[data-carousel]");
  if (track) {
    const prev = $("[data-carousel-prev]"), next = $("[data-carousel-next]");
    const step = () => (track.firstElementChild ? track.firstElementChild.getBoundingClientRect().width + 24 : 300);
    const update = () => {
      prev.disabled = track.scrollLeft < 4;
      next.disabled = track.scrollLeft + track.clientWidth > track.scrollWidth - 4;
    };
    prev.addEventListener("click", () => track.scrollBy({ left: -step(), behavior: reduce ? "auto" : "smooth" }));
    next.addEventListener("click", () => track.scrollBy({ left: step(), behavior: reduce ? "auto" : "smooth" }));
    track.addEventListener("scroll", update, { passive: true });
    addEventListener("resize", update);
    update();
  }

  /* ---------- reveal + counters ---------- */
  const countUp = (el) => {
    const target = parseInt(el.dataset.count, 10);
    if (reduce || target <= 1) return;
    const t0 = performance.now(), dur = 1400;
    const tick = (t) => {
      const p = Math.min(1, (t - t0) / dur);
      el.textContent = String(Math.round((1 - Math.pow(2, -10 * p)) * target));
      if (p < 1) requestAnimationFrame(tick);
    };
    el.textContent = "0";
    requestAnimationFrame(tick);
  };
  const revealEls = $$("[data-reveal]");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add("is-in");
      $$("[data-count]", en.target).forEach(countUp);
      io.unobserve(en.target);
    }), { rootMargin: "0px 0px -8% 0px" });
    revealEls.forEach((el) => io.observe(el));
  } else revealEls.forEach((el) => el.classList.add("is-in"));

  /* ---------- products page filter ---------- */
  const grid = $("[data-product-grid]");
  if (grid) {
    const cards = $$(".p-card", grid);
    const count = $("[data-result-count]");
    const buttons = $$("[data-filter]");
    const apply = (cat, push) => {
      if (!buttons.some((b) => b.dataset.filter === cat)) cat = "all";
      buttons.forEach((b) => b.classList.toggle("is-on", b.dataset.filter === cat));
      let shown = 0;
      cards.forEach((c) => {
        const on = cat === "all" || c.dataset.cat === cat;
        c.hidden = !on;
        if (on) { shown++; c.classList.add("is-in"); }
      });
      const label = cat === "all" ? "all" : (buttons.find((b) => b.dataset.filter === cat) || {}).textContent;
      count.textContent = cat === "all" ? `Showing all ${shown} products` : `Showing ${shown} products in ${label}`;
      if (push) history.replaceState(null, "", cat === "all" ? location.pathname : `?cat=${cat}`);
    };
    buttons.forEach((b) => b.addEventListener("click", () => apply(b.dataset.filter, true)));
    apply(new URLSearchParams(location.search).get("cat") || "all", false);
  }

  /* ---------- enquiry list (kept in this browser) ---------- */
  const STORE = "nahar-enquiry";
  let list = [];
  try { list = JSON.parse(localStorage.getItem(STORE) || "[]").filter((v) => typeof v === "string"); } catch { list = []; }
  const addBtns = $$("[data-add]");
  const pill = $("[data-enquiry-pill]");
  const countEl = $("[data-enquiry-count]");
  const tokens = $("[data-tokens]");
  const tokensEmpty = $("[data-tokens-empty]");
  const announcer = $("[data-announce]");
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(list)); } catch { /* private mode */ } };

  const setPressed = (btn, on, animate) => {
    if (btn.getAttribute("aria-pressed") === String(on)) return;
    btn.setAttribute("aria-pressed", String(on));
    const label = $(".add-label", btn);
    if (!label) return;
    const text = on ? label.dataset.on : label.dataset.off;
    if (!animate || reduce) { label.textContent = text; return; }
    label.classList.add("is-swapping");
    setTimeout(() => { label.textContent = text; label.classList.remove("is-swapping"); }, 120);
  };
  const render = (changed = null, added = false) => {
    addBtns.forEach((b) => setPressed(b, list.includes(b.dataset.add), b.dataset.add === changed));
    if (tokens) {
      tokens.textContent = "";
      list.forEach((name) => {
        const li = document.createElement("li");
        li.className = `token${added && name === changed ? " is-new" : ""}`;
        const span = document.createElement("span"); span.textContent = name;
        const x = document.createElement("button");
        x.type = "button"; x.className = "token-x"; x.dataset.remove = name;
        x.setAttribute("aria-label", `Remove ${name}`);
        x.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-x"/></svg>';
        li.append(span, x); tokens.appendChild(li);
      });
      if (tokensEmpty) tokensEmpty.hidden = list.length > 0;
    }
    if (countEl) {
      countEl.textContent = String(list.length);
      if (changed && !reduce) { countEl.classList.remove("is-bump"); void countEl.offsetWidth; countEl.classList.add("is-bump"); }
    }
    if (pill) pill.classList.toggle("is-visible", list.length > 0 && document.body.dataset.page !== "contact");
  };
  const toggle = (name) => {
    const i = list.indexOf(name); const added = i < 0;
    if (added) list.push(name); else list.splice(i, 1);
    save(); render(name, added);
    if (announcer) announcer.textContent = `${added ? "Added" : "Removed"} ${name}. ${list.length} item${list.length === 1 ? "" : "s"} in your enquiry.`;
  };
  addBtns.forEach((b) => b.addEventListener("click", () => toggle(b.dataset.add)));
  if (tokens) tokens.addEventListener("click", (e) => {
    const x = e.target.closest("[data-remove]");
    if (!x) return;
    const idx = Array.from(tokens.children).indexOf(x.closest("li"));
    toggle(x.dataset.remove);
    const nextLi = tokens.children[Math.min(idx, tokens.children.length - 1)];
    if (nextLi) $(".token-x", nextLi).focus(); else if (tokensEmpty) $("a", tokensEmpty).focus();
  });
  addEventListener("storage", (e) => {
    if (e.key !== STORE) return;
    try { list = JSON.parse(e.newValue || "[]"); } catch { list = []; }
    render();
  });
  render();

  /* ---------- toast ---------- */
  const toastEl = $("[data-toast]");
  let toastTimer = 0;
  const toast = (msg) => {
    if (!toastEl) return;
    toastEl.textContent = msg; toastEl.classList.add("is-visible");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => toastEl.classList.remove("is-visible"), 5500);
  };

  /* ---------- enquiry form -> email ---------- */
  const form = $("[data-form]");
  if (form) {
    const okEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
    const setErr = (el, msg) => {
      const err = document.getElementById(`${el.id}-err`);
      if (msg) { el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", err.id); err.textContent = msg; }
      else { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); if (err) err.textContent = ""; }
    };
    ["f-name", "f-email"].forEach((id) => {
      const el = document.getElementById(id);
      el.addEventListener("input", () => {
        if (el.getAttribute("aria-invalid") !== "true") return;
        if (id === "f-email" ? okEmail(el.value.trim()) : el.value.trim()) setErr(el, "");
      });
    });
    const label = $("[data-submit-label]", form);
    label.classList.add("btn-label-swap");
    const swap = (t) => { label.classList.add("is-swapping"); setTimeout(() => { label.textContent = t; label.classList.remove("is-swapping"); }, 140); };
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const d = new FormData(form);
      const g = (k) => String(d.get(k) || "").trim();
      const name = document.getElementById("f-name"), email = document.getElementById("f-email");
      let bad = null;
      if (!g("name")) { setErr(name, "Please tell us your name."); bad = bad || name; } else setErr(name, "");
      if (!okEmail(g("email"))) { setErr(email, "Please enter a valid email so we can reply."); bad = bad || email; } else setErr(email, "");
      if (bad) { bad.focus(); return; }
      const what = list.length === 0 ? "jute products" : list.length <= 2 ? list.join(", ") : `${list.length} jute products`;
      const subject = `Quotation request: ${what}${g("org") ? ` (${g("org")})` : ""}`;
      const lines = [
        `Name: ${g("name")}`,
        g("org") && `Organization: ${g("org")}`,
        `Email: ${g("email")}`,
        g("phone") && `Phone / WhatsApp: ${g("phone")}`,
        list.length ? `Products:\n${list.map((p) => `- ${p}`).join("\n")}` : "Products: see details below",
        g("qty") && `Total requirement: ${g("qty")} ${g("unit")}`,
        g("term") && g("term") !== "Not sure yet" && `Trade term: ${g("term")}`,
        g("port") && `Port of destination: ${g("port")}`,
        g("country") && `Country: ${g("country")}`,
        `Preferred contact: ${g("method") || "Email"}`,
        g("message") && `\nDetails:\n${g("message")}`,
      ].filter(Boolean);
      const submit = $("[data-submit]", form);
      swap("Opening your email app…"); submit.disabled = true;
      setTimeout(() => {
        location.href = `mailto:${SITE.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
        toast("Your enquiry is written out in your email app. Press send and we’ll reply soon.");
        setTimeout(() => { submit.disabled = false; swap("Send enquiry"); }, 2200);
      }, 300);
    });
  }

  /* ---------- year ---------- */
  $$("[data-year]").forEach((el) => { el.textContent = String(new Date().getFullYear()); });
})();
