/* Nahar Trading International: interactions and scroll effects.
   No dependencies. Scroll-linked work runs in one rAF pass and writes
   transform/opacity directly on the element that moves. */
(() => {
  "use strict";

  /* ------------------------------------------------------------------
     Contact details. Fill these in before the site goes live: each one
     that is set appears in the Contact section, and `email` becomes the
     address the enquiry form writes to.
     ------------------------------------------------------------------ */
  const SITE = {
    email: "",      // e.g. "sales@your-domain.com"
    phone: "",      // e.g. "+880 1XXX-XXXXXX"
    whatsapp: "",   // digits with country code, e.g. "8801XXXXXXXXX"
  };

  const root = document.documentElement;
  root.classList.add("js");

  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
  const reduceMQ = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reduce = reduceMQ.matches;

  /* ---------------- split text into words ---------------- */
  function splitWords(el, wordClass, innerClass) {
    const words = [];
    const walk = (node) => {
      Array.from(node.childNodes).forEach((child) => {
        if (child.nodeType === Node.TEXT_NODE) {
          const parts = child.textContent.split(/(\s+)/);
          const frag = document.createDocumentFragment();
          parts.forEach((part) => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
            const w = document.createElement("span");
            w.className = wordClass;
            if (innerClass) {
              const inner = document.createElement("span");
              inner.className = innerClass;
              inner.textContent = part;
              w.appendChild(inner);
            } else {
              w.textContent = part;
            }
            frag.appendChild(w);
            words.push(w);
          });
          child.replaceWith(frag);
        } else if (child.nodeType === Node.ELEMENT_NODE && child.tagName !== "BR") {
          walk(child);
        }
      });
    };
    walk(el);
    return words;
  }

  $$("[data-split], [data-split-hero]").forEach((el) => {
    splitWords(el, "w", "w-i").forEach((w, i) => w.firstChild.style.setProperty("--wi", i));
  });

  const scrubEl = $("[data-scrub]");
  const scrubWords = scrubEl ? splitWords(scrubEl, "sw") : [];

  /* ---------------- stagger indexes ---------------- */
  $$("[data-stagger]").forEach((group) => {
    $$("[data-reveal]", group).forEach((el, i) => el.style.setProperty("--i", i));
  });
  $$("[data-footer-word] span").forEach((s, i) => s.style.setProperty("--i", i));
  $$(".mobile-menu-nav a").forEach((a, i) => a.style.setProperty("--i", i));

  /* ---------------- contact details from SITE ---------------- */
  const contactList = $("[data-contact-list]");
  if (contactList) {
    const rows = [];
    if (SITE.phone) rows.push(["i-phone", "Phone", `<a href="tel:${SITE.phone.replace(/[^+\d]/g, "")}">${SITE.phone}</a>`]);
    if (SITE.whatsapp) rows.push(["i-chat", "WhatsApp", `<a href="https://wa.me/${SITE.whatsapp.replace(/\D/g, "")}" target="_blank" rel="noopener">Message us on WhatsApp</a>`]);
    if (SITE.email) rows.push(["i-mail", "Email", `<a href="mailto:${SITE.email}">${SITE.email}</a>`]);
    rows.forEach(([icon, k, v]) => {
      const li = document.createElement("li");
      li.setAttribute("data-reveal", "");
      li.innerHTML = `<span class="contact-icon"><svg class="icon"><use href="#${icon}"/></svg></span><div><p class="contact-k">${k}</p><p class="contact-v">${v}</p></div>`;
      contactList.appendChild(li);
    });
    $$("[data-reveal]", contactList).forEach((el, i) => el.style.setProperty("--i", i));
  }

  /* ---------------- hero entrance (after fonts, max 700 ms wait) ---------------- */
  let loaded = false;
  const markLoaded = () => {
    if (loaded) return;
    loaded = true;
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add("is-loaded")));
  };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(markLoaded);
  setTimeout(markLoaded, 700);

  /* ---------------- reveal on scroll ---------------- */
  const revealTargets = $$("[data-reveal], [data-split], [data-footer-word]");
  const onReveal = (el) => {
    el.classList.add("is-in");
    if (el.matches("[data-count]") || el.querySelector("[data-count]")) {
      $$("[data-count]", el).forEach(countUp);
    }
  };
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        onReveal(entry.target);
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.01 });
    revealTargets.forEach((el) => io.observe(el));
    // contact rows added above were not in the first query
    $$("[data-contact-list] [data-reveal]").forEach((el) => io.observe(el));
  } else {
    revealTargets.forEach(onReveal);
  }

  /* ---------------- count up ---------------- */
  function countUp(el) {
    if (el.dataset.counted) return;
    el.dataset.counted = "1";
    const target = parseInt(el.dataset.count, 10);
    if (reduce || target <= 1) { el.textContent = String(target); return; }
    const dur = 1400;
    const start = performance.now();
    const ease = (t) => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)); // ease-out expo
    el.textContent = "0";
    const tick = (now) => {
      const t = clamp((now - start) / dur);
      el.textContent = String(Math.round(ease(t) * target));
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  /* ---------------- elements used by the scroll loop ---------------- */
  const header = $("[data-header]");
  const progressBar = $(".progress-bar");
  const heroParallax = $("[data-hero-parallax]");
  const heroSection = $(".hero");
  const process = $("[data-process]");
  const processTrack = $("[data-process-track]");
  const processFill = $("[data-process-fill]");
  const thread = $("[data-thread]");
  const threadWrap = $(".why-thread");
  const knots = $$("[data-knot]");
  const orderWrap = $(".order-wrap");
  const orderFill = $("[data-order-fill]");
  const orderSteps = $$("[data-step]");
  const menu = $("[data-menu]");

  let vh = window.innerHeight;
  let docH = 1;
  let heroSlack = 30;
  let processDist = 0;
  let pinned = false;
  let lastY = window.scrollY;
  let ticking = false;
  let menuOpen = false;

  function setupProcess() {
    if (!process || !processTrack) return;
    const enable = !reduce && window.innerWidth >= 1024 && window.innerHeight >= 600;
    pinned = enable;
    process.classList.toggle("is-pinned", enable);
    if (!enable) {
      process.style.height = "";
      processTrack.style.transform = "";
      return;
    }
    processTrack.style.transform = "translate3d(0,0,0)";
    processDist = Math.max(0, processTrack.scrollWidth - process.clientWidth);
    // scroll distance = horizontal distance, plus one screen of pin
    process.style.height = `${processDist + vh}px`;
  }

  function measure() {
    vh = window.innerHeight;
    // the parallax layer overhangs the frame by 4% on each side
    const frame = heroParallax && heroParallax.parentElement;
    if (frame) heroSlack = frame.offsetHeight * 0.035;
    setupProcess();
    docH = Math.max(1, document.documentElement.scrollHeight - vh);
  }

  function update() {
    ticking = false;
    const y = window.scrollY;
    const dy = y - lastY;

    // progress bar
    if (progressBar) progressBar.style.transform = `scaleX(${clamp(y / docH)})`;

    // header: frosted once scrolled, hides going down, returns going up
    if (header) {
      header.classList.toggle("is-scrolled", y > 8);
      if (!menuOpen) {
        if (y > 160 && dy > 4) header.classList.add("is-hidden");
        else if (dy < -4 || y <= 160) header.classList.remove("is-hidden");
      }
    }

    if (!reduce) {
      // hero parallax (only while the hero is on screen)
      if (heroParallax && y < vh * 1.2) {
        heroParallax.style.transform = `translate3d(0, ${Math.min(y * 0.05, heroSlack).toFixed(2)}px, 0)`;
      }

      // statement: words light up as it scrolls through
      if (scrubEl && scrubWords.length) {
        const r = scrubEl.getBoundingClientRect();
        if (r.bottom > 0 && r.top < vh) {
          const p = clamp((vh * 0.88 - r.top) / (r.height + vh * 0.38));
          const lit = p * (scrubWords.length + 4);
          scrubWords.forEach((w, i) => {
            const o = 0.16 + 0.84 * clamp(lit - i);
            w.style.opacity = o.toFixed(3);
          });
        }
      }

      // process: vertical scroll drives the horizontal track
      if (pinned) {
        const r = process.getBoundingClientRect();
        const total = r.height - vh;
        const p = total > 0 ? clamp(-r.top / total) : 0;
        processTrack.style.transform = `translate3d(${(-p * processDist).toFixed(1)}px, 0, 0)`;
        if (processFill) processFill.style.transform = `scaleX(${p.toFixed(4)})`;
      }

      // why jute: the thread draws itself and ties each knot
      if (thread && threadWrap) {
        const r = threadWrap.getBoundingClientRect();
        if (r.bottom > -100 && r.top < vh + 100) {
          const p = clamp((vh * 0.92 - r.top) / (vh * 0.55));
          thread.style.strokeDashoffset = String(1 - p);
          thread.style.opacity = p > 0.002 ? "1" : "0";
          knots.forEach((k) => k.classList.toggle("is-on", p >= parseFloat(k.dataset.knot)));
        }
      }

      // ordering: line fills, steps light up
      if (orderWrap && orderFill) {
        const r = orderWrap.getBoundingClientRect();
        if (r.bottom > -100 && r.top < vh + 100) {
          const vertical = window.innerWidth <= 860;
          const p = vertical
            ? clamp((vh * 0.7 - r.top) / Math.max(1, r.height))
            : clamp((vh * 0.85 - r.top) / (vh * 0.45));
          orderFill.style.setProperty("--p", p.toFixed(4));
          const n = orderSteps.length;
          orderSteps.forEach((s, i) => s.classList.toggle("is-active", p >= (n > 1 ? i / (n - 1) : 0) - 0.001));
        }
      }
    }

    marqueeImpulse(dy);
    lastY = y;
  }

  function requestTick() {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }

  /* ---------------- marquee: steady drift, nudged by scroll ---------------- */
  const marquee = $("[data-marquee]");
  const mqTrack = $("[data-marquee-track]");
  let mqX = 0, mqW = 0, mqDir = 1, mqBoost = 0, mqVisible = false, mqRAF = 0, mqLast = 0;

  function marqueeSetup() {
    if (!mqTrack) return;
    const group = mqTrack.firstElementChild;
    // enough copies to always cover the screen twice
    $$(".marquee-group", mqTrack).slice(1).forEach((g) => g.remove());
    mqW = group.getBoundingClientRect().width;
    const copies = Math.max(2, Math.ceil((window.innerWidth * 2) / Math.max(1, mqW)) + 1);
    for (let i = 1; i < copies; i++) {
      const clone = group.cloneNode(true);
      clone.setAttribute("aria-hidden", "true");
      mqTrack.appendChild(clone);
    }
  }
  function marqueeImpulse(dy) {
    if (!dy || reduce) return;
    mqDir = dy > 0 ? 1 : -1;
    mqBoost = Math.min(Math.abs(dy), 80);
  }
  function marqueeFrame(t) {
    if (!mqVisible || reduce) { mqRAF = 0; return; }
    const dt = mqLast ? Math.min(64, t - mqLast) : 16;
    mqLast = t;
    mqX -= mqDir * (45 * dt / 1000 + mqBoost * 0.3);
    mqBoost *= 0.9;
    if (mqW > 0) {
      if (mqX <= -mqW) mqX += mqW;
      if (mqX > 0) mqX -= mqW;
    }
    mqTrack.style.transform = `translate3d(${mqX.toFixed(2)}px, 0, 0)`;
    mqRAF = requestAnimationFrame(marqueeFrame);
  }
  function marqueeStart() {
    if (mqRAF || reduce || !mqVisible) return;
    mqLast = 0;
    mqRAF = requestAnimationFrame(marqueeFrame);
  }
  if (marquee && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      mqVisible = e.isIntersecting;
      if (mqVisible) marqueeStart();
    }).observe(marquee);
  }

  /* ---------------- reduced motion: show final states ---------------- */
  function applyReducedStatics() {
    if (!reduce) return;
    scrubWords.forEach((w) => { w.style.opacity = "1"; });
    if (thread) { thread.style.strokeDashoffset = "0"; thread.style.opacity = "1"; }
    knots.forEach((k) => k.classList.add("is-on"));
    if (orderFill) orderFill.style.setProperty("--p", "1");
    orderSteps.forEach((s) => s.classList.add("is-active"));
    if (heroParallax) heroParallax.style.transform = "";
    if (mqTrack) mqTrack.style.transform = "";
  }

  reduceMQ.addEventListener?.("change", (e) => {
    reduce = e.matches;
    measure();
    applyReducedStatics();
    if (!reduce) marqueeStart();
    requestTick();
  });

  /* ---------------- active nav link ---------------- */
  const navLinks = $$("[data-nav]");
  if (navLinks.length && "IntersectionObserver" in window) {
    const sections = navLinks.map((a) => document.getElementById(a.dataset.nav)).filter(Boolean);
    const navIO = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        const id = entry.target.id;
        const link = navLinks.find((a) => a.dataset.nav === id);
        if (!link) return;
        if (entry.isIntersecting) {
          navLinks.forEach((a) => a.removeAttribute("aria-current"));
          link.setAttribute("aria-current", "true");
        } else if (link.hasAttribute("aria-current")) {
          link.removeAttribute("aria-current");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach((s) => navIO.observe(s));
  }

  /* ---------------- mobile menu ---------------- */
  const menuBtn = $("[data-menu-btn]");
  if (menu && menuBtn) {
    menu.hidden = false;
    menu.inert = true;
    const setMenu = (open) => {
      menuOpen = open;
      menu.classList.toggle("is-open", open);
      menu.inert = !open;
      menuBtn.setAttribute("aria-expanded", String(open));
      root.classList.toggle("menu-open", open);
      if (open) {
        header.classList.remove("is-hidden");
        const first = $("a", menu);
        if (first) first.focus({ preventScroll: true });
      }
    };
    menuBtn.addEventListener("click", () => setMenu(!menuOpen));
    $$("a", menu).forEach((a) => a.addEventListener("click", () => setMenu(false)));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menuOpen) { setMenu(false); menuBtn.focus(); }
    });
    window.addEventListener("resize", () => { if (menuOpen && window.innerWidth >= 1024) setMenu(false); });
  }

  /* ---------------- toast ---------------- */
  const toastEl = $("[data-toast]");
  let toastTimer = 0;
  let toastRemaining = 0;
  let toastStarted = 0;
  function hideToast() { toastEl.classList.remove("is-visible"); }
  function toast(message, ms = 5000) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastRemaining = ms;
    toastStarted = Date.now();
    toastTimer = setTimeout(hideToast, ms);
  }
  // pause the timer while the tab is hidden (e.g. the mail app took focus)
  document.addEventListener("visibilitychange", () => {
    if (!toastEl || !toastEl.classList.contains("is-visible")) return;
    if (document.hidden) {
      clearTimeout(toastTimer);
      toastRemaining = Math.max(1500, toastRemaining - (Date.now() - toastStarted));
    } else {
      toastStarted = Date.now();
      toastTimer = setTimeout(hideToast, toastRemaining);
    }
  });

  /* ---------------- "Enquire about this" → form ---------------- */
  const form = $("[data-form]");
  $$("[data-enquire]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      if (!form) return;
      e.preventDefault();
      const value = btn.dataset.enquire;
      const box = $$('input[name="product"]', form).find((i) => i.value === value);
      if (box) box.checked = true;
      const contact = document.getElementById("contact");
      contact.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
      history.replaceState(null, "", "#contact");
      if (box) {
        const chip = box.closest(".chip");
        setTimeout(() => {
          box.focus({ preventScroll: true });
          chip.classList.remove("is-flash");
          void chip.offsetWidth; // restart the one-shot flash
          chip.classList.add("is-flash");
        }, reduce ? 0 : 650);
      }
    });
  });

  /* ---------------- enquiry form → email ---------------- */
  if (form) {
    const submit = $("[data-submit]", form);
    const label = $("[data-submit-label]", form);
    const emailOK = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);

    const setError = (input, msg) => {
      const err = document.getElementById(`${input.id}-err`);
      if (msg) {
        input.setAttribute("aria-invalid", "true");
        if (err) { err.textContent = msg; input.setAttribute("aria-describedby", err.id); }
      } else {
        input.removeAttribute("aria-invalid");
        if (err) err.textContent = "";
        input.removeAttribute("aria-describedby");
      }
    };
    // clear an error as soon as the field is fixed (never nag while typing)
    ["f-name", "f-email"].forEach((id) => {
      const input = document.getElementById(id);
      input.addEventListener("input", () => {
        if (input.getAttribute("aria-invalid") !== "true") return;
        const ok = id === "f-email" ? emailOK(input.value.trim()) : input.value.trim().length > 0;
        if (ok) setError(input, "");
      });
    });

    const swapLabel = (text) => {
      label.classList.add("is-swapping");
      setTimeout(() => { label.textContent = text; label.classList.remove("is-swapping"); }, 140);
    };

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const data = new FormData(form);
      const get = (k) => String(data.get(k) || "").trim();
      const name = document.getElementById("f-name");
      const email = document.getElementById("f-email");

      let firstBad = null;
      if (!get("name")) { setError(name, "Please tell us your name."); firstBad = firstBad || name; } else setError(name, "");
      if (!emailOK(get("email"))) { setError(email, "Please enter a valid email so we can reply."); firstBad = firstBad || email; } else setError(email, "");
      if (firstBad) { firstBad.focus(); return; }

      const products = data.getAll("product").map(String);
      const subject = `Quotation request: ${products.length ? products.join(", ") : "jute products"}${get("company") ? ` (${get("company")})` : ""}`;
      const lines = [
        `Name: ${get("name")}`,
        get("company") && `Company: ${get("company")}`,
        `Email: ${get("email")}`,
        get("phone") && `Phone / WhatsApp: ${get("phone")}`,
        `Products: ${products.length ? products.join(", ") : "Not specified"}`,
        get("quantity") && `Approximate quantity: ${get("quantity")}`,
        get("country") && `Delivery country: ${get("country")}`,
        get("message") && `\nSpecification / message:\n${get("message")}`,
      ].filter(Boolean);

      const href = `mailto:${SITE.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join("\n"))}`;
      swapLabel("Opening your email app…");
      submit.disabled = true;
      setTimeout(() => {
        window.location.href = href;
        toast("Your enquiry is written out in your email app. Press send and we’ll reply soon.");
        setTimeout(() => { submit.disabled = false; swapLabel("Send enquiry"); }, 2200);
      }, 300);
    });
  }

  /* ---------------- year ---------------- */
  const yearEl = $("[data-year]");
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ---------------- boot ---------------- */
  marqueeSetup();
  measure();
  applyReducedStatics();
  update();

  window.addEventListener("scroll", requestTick, { passive: true });
  let resizeTimer = 0;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { marqueeSetup(); measure(); requestTick(); }, 120);
  });
  window.addEventListener("load", () => { measure(); requestTick(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { marqueeSetup(); measure(); requestTick(); });
})();
