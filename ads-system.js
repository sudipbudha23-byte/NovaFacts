(() => {
  "use strict";
  const ads = [
    { image: "https://static.hilltopads.com/other/banners/pub/make_big_money/728x90.gif?v=1795373373", click: "https://plump-plastic.com/7JdpH1", alt: "HilltopAds advertisement" },
    { image: "https://static.hilltopads.com/other/banners/adv/ht_advantages/728x90.gif?v=1795373373", click: "https://plump-plastic.com/7JdpH1", alt: "HilltopAds advantages advertisement" },
    { image: "https://static.hilltopads.com/other/banners/adv/boost_roi/728x90.gif?v=1795373373", click: "https://plump-plastic.com/7JdpH1", alt: "HilltopAds boost ROI advertisement" }];
  let counter = 0;
  const isExternal = url => /^https:\/\//i.test(url);
  function creative(item) {
    if (item.direct) {
      const a = document.createElement("a");
      a.className = "nf-ad-direct";
      a.href = item.click;
      a.target = "_blank";
      a.rel = "nofollow sponsored noopener noreferrer";
      a.innerHTML = '<span><strong></strong><span></span></span><b>खोल्नुहोस् ↗</b>';
      a.querySelector("strong").textContent = item.title;
      a.querySelector("span span").textContent = item.description;
      return a;
    }
    const a = document.createElement("a");
    a.className = "nf-ad-link";
    a.href = item.click;
    a.target = "_blank";
    a.rel = "nofollow sponsored noopener noreferrer";
    const img = document.createElement("img");
    img.src = item.image;
    img.alt = item.alt;
    img.width = 728;
    img.height = 90;
    img.loading = "lazy";
    img.decoding = "async";
    a.appendChild(img);
    return a;
  }
  function slot(kind, rotate) {
    const wrap = document.createElement("aside");
    wrap.className = "nf-ad-slot nf-ad-slot--" + kind;
    wrap.setAttribute("aria-label", "Advertisement");
    const label = document.createElement("span");
    label.className = "nf-ad-label";
    label.textContent = "ADVERTISEMENT";
    const content = document.createElement("div");
    content.className = "nf-ad-content";
    wrap.append(label, content);
    let index = counter++ % ads.length;
    const render = () => {
      content.replaceChildren(creative(ads[index]));
      index = (index + 1) % ads.length;
    };
    render();
    if (rotate) window.setInterval(render, 18000);
    return wrap;
  }
  function rail() {
    const wrap = document.createElement("aside");
    wrap.className = "nf-ad-rail-fixed";
    wrap.setAttribute("aria-label", "Vertical advertisement column");
    const title = document.createElement("span");
    title.className = "nf-ad-label";
    title.textContent = "ADVERTISEMENT";
    wrap.appendChild(title);
    ads.forEach(item => {
      const unit = document.createElement("div");
      unit.className = "nf-ad-slot";
      unit.appendChild(creative(item));
      wrap.appendChild(unit);
    });
    return wrap;
  }
  function after(node, target) { if (node && target && target.parentNode) target.parentNode.insertBefore(node, target.nextSibling); }
  function before(node, target) { if (node && target && target.parentNode) target.parentNode.insertBefore(node, target); }
  function addRailToAside(aside) {
    if (aside) aside.insertBefore(slot("rail", true), aside.firstChild);
    else document.body.appendChild(rail());
  }
  function init() {
    const path = location.pathname.toLowerCase();
    if (path.endsWith("/index.html") || path === "/" || path.endsWith("/")) {
      document.querySelectorAll(".hilltop-ad").forEach(el => el.remove());
      const welcome = document.querySelector(".welcome");
      const newsGrid = document.getElementById("newsGrid");
      const quiz = document.getElementById("quiz");
      after(slot("horizontal", true), welcome);
      after(slot("horizontal", true), newsGrid);
      before(slot("horizontal", true), quiz);
      addRailToAside(document.querySelector(".right-sidebar"));
    } else if (path.includes("gpacalculator")) {
      const hero = document.querySelector("main .hero");
      const result = document.getElementById("resultSection");
      after(slot("horizontal", true), hero);
      after(slot("horizontal", true), result);
      document.body.appendChild(rail());
    } else if (path.includes("black-holes")) {
      const main = document.querySelector("main");
      const definition = document.getElementById("definition");
      const quiz = document.getElementById("quiz");
      const sources = document.getElementById("sources");
      after(slot("horizontal", true), definition);
      before(slot("horizontal", true), quiz);
      before(slot("horizontal", true), sources);
      if (main) document.body.appendChild(rail());
    } else if (path.includes("news-detail")) {
      const details = document.getElementById("details");
      const source = document.querySelector(".source-box");
      const side = document.querySelector(".content-layout .sidebar");
      after(slot("horizontal", true), details);
      after(slot("horizontal", true), source);
      addRailToAside(side);
    } else if (path.includes("question-bank")) {
      const hero = document.querySelector("main .hero");
      const layout = document.querySelector("main .layout");
      const paper = document.getElementById("paper");
      after(slot("horizontal", true), hero);
      after(slot("horizontal", true), layout);
      before(slot("horizontal", true), paper);
      addRailToAside(document.querySelector(".layout aside"));
    }

    // Ensure every page that loads this shared script receives at least one ad slot.
    // Pages with their own placements above keep those placements unchanged.
    // A rail slot is intentionally hidden on mobile and narrow screens.
    // Do not count it as the page's only advertisement.
    function ensureVisibleAd() {
      if (document.querySelector(".nf-ad-slot:not(.nf-ad-slot--rail)")) return;
      const main = document.querySelector("main") || document.querySelector(".main-layout") || document.querySelector(".container");
      const footer = document.querySelector("footer");
      const ad = slot("horizontal", true);
      if (footer && footer.parentNode) footer.parentNode.insertBefore(ad, footer);
      else if (main) main.appendChild(ad);
      else document.body.appendChild(ad);
    }
    ensureVisibleAd();

    // Some pages finish rendering after DOMContentLoaded. Re-check after load
    // and when page scripts replace content, without duplicating an existing slot.
    if (!window.__nfAdKeepAlive) {
      window.__nfAdKeepAlive = true;
      window.addEventListener("load", ensureVisibleAd, { once: true });
      window.addEventListener("pageshow", ensureVisibleAd);
      const observer = new MutationObserver(() => {
        if (!document.querySelector(".nf-ad-slot:not(.nf-ad-slot--rail)")) ensureVisibleAd();
      });
      observer.observe(document.body, { childList: true, subtree: true });
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init, { once: true });
  else init();
})();

/* NovaFacts shared promotion banner + non-blocking popup notice */
(() => {
  "use strict";
  if (window.__novaFactsPromotionReady) return;
  window.__novaFactsPromotionReady = true;

  const style = document.createElement("style");
  style.textContent = `
    .nf-brand-banner{position:relative;display:flex;align-items:center;justify-content:space-between;gap:18px;width:min(100%,1180px);margin:16px auto;padding:17px 20px;border:1px solid rgba(214,169,65,.45);border-radius:16px;background:radial-gradient(circle at 90% 10%,rgba(255,255,255,.18),transparent 35%),linear-gradient(115deg,#101b35,#173e69 58%,#9b6b1b);color:#fff;box-shadow:0 8px 26px rgba(10,25,55,.14);font-family:Arial,sans-serif;box-sizing:border-box}
    .nf-brand-banner *{box-sizing:border-box}
    .nf-brand-copy{min-width:0}.nf-brand-kicker{display:block;margin-bottom:5px;color:#f4d58c;font-size:10px;font-weight:800;letter-spacing:1.8px}
    .nf-brand-banner h2{margin:0 0 5px;color:#fff;font-size:clamp(17px,2vw,22px);line-height:1.25}
    .nf-brand-banner p{margin:0;color:#e2eaf6;font-size:13px;line-height:1.5}
    .nf-brand-cta{flex-shrink:0;display:inline-flex;align-items:center;justify-content:center;padding:10px 15px;border-radius:9px;background:#f3ce78;color:#17233a!important;font-size:12px;font-weight:800;text-decoration:none!important;white-space:nowrap}
    .nf-brand-cta:hover{background:#ffe3a1}
    .nf-promo-toast{position:fixed;z-index:100000;right:18px;bottom:18px;width:min(360px,calc(100vw - 28px));padding:17px 42px 17px 17px;border:1px solid rgba(214,169,65,.55);border-radius:14px;background:#101b35;color:#fff;box-shadow:0 12px 38px rgba(0,0,0,.24);font-family:Arial,sans-serif;animation:nfToastIn .35s ease both}
    .nf-promo-toast strong{display:block;margin:0 0 5px;color:#f4d58c;font-size:14px}
    .nf-promo-toast p{margin:0;color:#e2eaf6;font-size:12px;line-height:1.55}
    .nf-promo-toast a{display:inline-block;margin-top:10px;color:#f4d58c;font-size:12px;font-weight:800;text-decoration:underline}
    .nf-promo-close{position:absolute;top:8px;right:9px;width:27px;height:27px;border:0;border-radius:50%;background:rgba(255,255,255,.12);color:#fff;font-size:19px;cursor:pointer}
    @keyframes nfToastIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
    @media(max-width:600px){.nf-brand-banner{align-items:flex-start;flex-direction:column;gap:12px;margin:13px auto;padding:15px}.nf-brand-cta{width:100%}.nf-promo-toast{right:10px;bottom:85px}}
    @media(prefers-reduced-motion:reduce){.nf-promo-toast{animation:none}}
  `;
  document.head.appendChild(style);

  function addBanner() {
    if (document.querySelector(".nf-brand-banner")) return;
    const banner = document.createElement("section");
    banner.className = "nf-brand-banner";
    banner.setAttribute("aria-label", "NovaFacts introduction");
    const copy = document.createElement("div");
    copy.className = "nf-brand-copy";
    const kicker = document.createElement("span");
    kicker.className = "nf-brand-kicker";
    kicker.textContent = "DISCOVER • LEARN • EXPLORE";
    const heading = document.createElement("h2");
    heading.textContent = "Explore more with NovaFacts";
    const description = document.createElement("p");
    description.textContent = "विज्ञान, अन्तरिक्ष, प्रविधि र निःशुल्क विद्यार्थी अध्ययन सामग्री एउटै ठाउँमा।";
    copy.append(kicker, heading, description);
    const link = document.createElement("a");
    link.className = "nf-brand-cta";
    link.href = "/Learn%20Study/";
    link.textContent = "अध्ययन सुरु गर्नुहोस् ↗";
    banner.append(copy, link);

    const target = document.querySelector("main") || document.querySelector(".main-layout") || document.querySelector(".container") || document.querySelector("header") || document.body;
    if (target === document.body) document.body.insertBefore(banner, document.body.firstChild);
    else if (target.tagName === "HEADER" || target.classList.contains("topbar")) target.insertAdjacentElement("afterend", banner);
    else target.insertAdjacentElement("afterbegin", banner);
  }

  function addToast() {
    try {
      const key = "nf_promo_notice_last_seen";
      const last = Number(localStorage.getItem(key) || 0);
      if (Date.now() - last < 24 * 60 * 60 * 1000) return;
      localStorage.setItem(key, String(Date.now()));
    } catch (_) {}
    const toast = document.createElement("aside");
    toast.className = "nf-promo-toast";
    toast.setAttribute("role", "status");
    const close = document.createElement("button");
    close.className = "nf-promo-close";
    close.type = "button";
    close.setAttribute("aria-label", "Close notification");
    close.textContent = "×";
    close.addEventListener("click", () => toast.remove());
    const title = document.createElement("strong");
    title.textContent = "NovaFacts मा स्वागत छ!";
    const message = document.createElement("p");
    message.textContent = "नयाँ विज्ञान समाचार र निःशुल्क अध्ययन सामग्री हेर्नुहोस्।";
    const link = document.createElement("a");
    link.href = "/Learn%20Study/";
    link.textContent = "Study Portal खोल्नुहोस् ↗";
    toast.append(close, title, message, link);
    document.body.appendChild(toast);
    window.setTimeout(() => { if (toast.isConnected) toast.remove(); }, 10000);
  }

  // Load the shared responsive stylesheet on every page that includes this script.
  if (!document.querySelector('link[data-nf-responsive="true"]')) {
    const responsive = document.createElement("link");
    responsive.rel = "stylesheet";
    responsive.href = "/ads-system.css";
    responsive.dataset.nfResponsive = "true";
    document.head.appendChild(responsive);
  }

  function initPromotion() {
    addBanner();
    window.setTimeout(addToast, 2200);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initPromotion, { once: true });
  else initPromotion();
})();
