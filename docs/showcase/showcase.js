/* UI controller for docs/showcase/index.html (classic non-ESM IIFE, textContent/setAttribute only). */
(function () {
  "use strict";
  var root = document.getElementById("cad-showcase-v12");
  if (!root) { return; }
  var docEl = document.documentElement;
  var byId = function (id) { return document.getElementById(id); };
  var tabList = root.querySelector(".ic-tabs");
  var tabs = tabList ? Array.prototype.slice.call(tabList.querySelectorAll(".ic-tab")) : [];
  var panels = tabs.map(function (t) { return byId(t.getAttribute("aria-controls")); });
  var langBtns = Array.prototype.slice.call(root.querySelectorAll("[data-lang-btn]"));
  var curLang = root.getAttribute("data-lang") === "zh" ? "zh" : "en";

  function selectTab(index) {
    tabs.forEach(function (tab, i) {
      var sel = i === index;
      tab.setAttribute("aria-selected", String(sel));
      tab.tabIndex = sel ? 0 : -1;
      if (panels[i]) { panels[i].hidden = !sel; }
    });
  }
  function setupToggle(btnAttr, panelAttr) {
    var btns = Array.prototype.slice.call(root.querySelectorAll("[" + btnAttr + "]"));
    var items = Array.prototype.slice.call(root.querySelectorAll("[" + panelAttr + "]"));
    if (!btns.length || !items.length) { return; }
    function activate(val) {
      btns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute(btnAttr) === val)); });
      items.forEach(function (el) { el.hidden = el.getAttribute(panelAttr) !== val; });
    }
    btns.forEach(function (b) { b.addEventListener("click", function () { activate(b.getAttribute(btnAttr)); }); });
    activate(btns[0].getAttribute(btnAttr));
  }

  if (tabList && tabs.length) {
    tabList.setAttribute("role", "tablist");
    tabs.forEach(function (tab, i) {
      tab.setAttribute("role", "tab");
      if (panels[i]) { panels[i].setAttribute("role", "tabpanel"); panels[i].setAttribute("aria-labelledby", tab.id); panels[i].tabIndex = 0; }
      tab.addEventListener("click", function () { selectTab(i); });
      tab.addEventListener("keydown", function (ev) {
        var map = { ArrowLeft: (i - 1 + tabs.length) % tabs.length, ArrowRight: (i + 1) % tabs.length, Home: 0, End: tabs.length - 1 };
        if (map[ev.key] === undefined) { return; }
        ev.preventDefault(); selectTab(map[ev.key]); tabs[map[ev.key]].focus();
      });
    });
  }
  setupToggle("data-example", "data-example-panel");
  setupToggle("data-concept", "data-concept-panel");

  var dlg = byId("ic-lightbox"), zImg = byId("ic-lightbox-img"), zScale = byId("ic-lightbox-scale");
  var zPct = byId("ic-lightbox-pct"), zCap = byId("ic-lightbox-caption"), zClose = byId("ic-lightbox-close");
  var activeCap = { en: "Showcase preview", zh: "图片预览" };
  function syncLightboxCaption() {
    if (!zCap || !zImg) { return; }
    var txt = curLang === "zh" ? activeCap.zh : activeCap.en;
    zCap.textContent = txt;
    zImg.setAttribute("alt", txt);
  }
  function openLightbox(src, imgEl) {
    if (!dlg || typeof dlg.showModal !== "function") { return; }
    var fallback = (imgEl && imgEl.getAttribute("alt")) || "Showcase preview";
    activeCap = {
      en: (imgEl && imgEl.getAttribute("data-caption-en")) || fallback,
      zh: (imgEl && imgEl.getAttribute("data-caption-zh")) || "图片预览"
    };
    zImg.setAttribute("src", src);
    syncLightboxCaption();
    zScale.value = "100"; zImg.style.width = "100%"; zPct.textContent = "100%";
    dlg.showModal();
  }
  if (dlg && zImg && zScale && zClose) {
    root.querySelectorAll("img.ic-drawing").forEach(function (img) {
      img.addEventListener("click", function () { openLightbox(img.getAttribute("src"), img); });
    });
    root.querySelectorAll("[data-zoom-target]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = btn.getAttribute("data-zoom-target"), img = root.querySelector('img[src="' + target + '"]');
        openLightbox(target, img);
      });
    });
    zScale.addEventListener("input", function () { zImg.style.width = zScale.value + "%"; zPct.textContent = zScale.value + "%"; });
    zClose.addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (ev) { if (ev.target === dlg) { dlg.close(); } });
  }

  var pg = byId("ic-playground"), core = window.CadShowcasePlayground;
  if (pg && core) { pg.querySelectorAll("[disabled]").forEach(function (el) { el.disabled = false; }); }
  var setBadge = function (el, ok, txt) { if (el) { el.textContent = txt; el.setAttribute("class", ok ? "ic-badge-ok" : "ic-badge-fail"); } };
  var l1C01 = byId("lab1-c01-c1"), l1C02 = byId("lab1-c02-c2"), l1C04 = byId("lab1-c04-fail");
  function updateLab1() {
    if (!core || !l1C01 || !l1C02 || !l1C04) { return; }
    var zh = curLang === "zh", v1 = parseInt(l1C01.value, 10), v2 = parseInt(l1C02.value, 10);
    byId("lab1-c01-c1-val").textContent = String(v1); byId("lab1-c02-c2-val").textContent = String(v2);
    var res = core.evaluateSensitivity128({
      C01: { gates: { G1: "PASS_CONCEPT", G2: "PASS_CONCEPT", G3: "PASS_CONCEPT", G4: "PASS_CONCEPT" }, points: { C1: v1, C2: 5, C3: 5, C4: 4, C5: 3, C6: 4, C7: 4 } },
      C02: { gates: { G1: "PASS_CONCEPT", G2: "PASS_CONCEPT", G3: "PASS_CONCEPT", G4: "PASS_CONCEPT" }, points: { C1: 4, C2: v2, C3: 4, C4: 5, C5: 4, C6: 5, C7: 3 } },
      C04: { gates: { G1: "PASS_CONCEPT", G2: l1C04.checked ? "FAIL" : "PASS_CONCEPT", G3: "PASS_CONCEPT", G4: "PASS_CONCEPT" }, points: { C1: 5, C2: 5, C3: 5, C4: 5, C5: 5, C6: 5, C7: 5 } }
    });
    var c04Txt = res.candidates.C04.eligible ? res.scores.C04.toFixed(1) : (zh ? "已淘汰 (G2 FAIL)" : "EXCLUDED (G2 FAIL)");
    byId("lab1-scores").textContent = "C01=" + res.scores.C01.toFixed(1) + " | C02=" + res.scores.C02.toFixed(1) + " | C04=" + c04Txt;
    byId("lab1-flips").textContent = zh
      ? res.flips + " / 128 次反转（领跑方胜 " + res.leader_wins + "/128）"
      : res.flips + " / 128 flips (leader wins " + res.leader_wins + "/128)";
    byId("lab1-margin").textContent = zh
      ? res.leader + " 对 " + res.runner_up + "（分差 " + res.margin.toFixed(2) + "，区间 " + res.min_margin.toFixed(2) + ".." + res.max_margin.toFixed(2) + "）"
      : res.leader + " vs " + res.runner_up + " (margin " + res.margin.toFixed(2) + ", range " + res.min_margin.toFixed(2) + ".." + res.max_margin.toFixed(2) + ")";
    var champTxt = res.champion ? " (" + res.champion + ")" : (zh ? " (无冠军)" : " (no champion)");
    setBadge(byId("lab1-tier"), res.recommendation === "ROBUST_RECOMMENDATION", res.recommendation + champTxt);
  }
  [l1C01, l1C02, l1C04].forEach(function (el) { if (el) { el.addEventListener("input", updateLab1); el.addEventListener("change", updateLab1); } });

  var l2St = byId("lab2-thickness-state"), l2X = byId("lab2-bore-x"), l2D = byId("lab2-bore-d");
  function updateLab2() {
    if (!core || !l2St || !l2X || !l2D) { return; }
    var zh = curLang === "zh", st = l2St.value, bx = parseFloat(l2X.value), bd = parseFloat(l2D.value);
    byId("lab2-bore-x-val").textContent = bx.toFixed(0) + " mm"; byId("lab2-bore-d-val").textContent = bd.toFixed(0) + " mm";
    var tp = st === "undefined" ? { name: "thickness", state: "undefined", required: true } : { name: "thickness", state: st, value: 12, required: true };
    var pRes = core.evaluateParameterGate([{ name: "plate_width", state: "measured", value: 180, required: true }, tp, { name: "half_thickness", state: "derived", formula: "thickness / 2", required: true }]);
    var gRes = core.evaluatePlate2D({
      plate: { width_mm: 180, height_mm: 120, chamfer_mm: 20, min_edge_clearance_mm: 2, min_wall_mm: 0 },
      cuts: [{ id: "center_bore", kind: "hole", x: bx, y: 60, diameter_mm: bd },
             { id: "left_slot", kind: "slot", x1: 30, y1: 36, x2: 30, y2: 84, width_mm: 12 },
             { id: "right_slot", kind: "slot", x1: 150, y1: 36, x2: 150, y2: 84, width_mm: 12 }]
    });
    var halfLabel = zh ? "半厚=" : "half=";
    setBadge(byId("lab2-param-code"), pRes.allowed, pRes.code + (pRes.allowed ? " (" + halfLabel + pRes.resolved_values.half_thickness + " mm)" : " [" + pRes.blocking_parameters.join(", ") + "]"));
    setBadge(byId("lab2-geom-code"), gRes.allowed, gRes.code + (gRes.worst_overlap_mm !== null ? " (" + gRes.worst_overlap_mm.toFixed(2) + " mm)" : ""));
    byId("lab2-wall-gap").textContent = gRes.min_cut_clearance_mm !== null ? gRes.min_cut_clearance_mm.toFixed(2) + " mm" : "n/a";
    byId("lab2-edge-gap").textContent = gRes.min_edge_clearance_mm !== null ? gRes.min_edge_clearance_mm.toFixed(2) + " mm" : "n/a";
    var ok = pRes.allowed && gRes.allowed;
    setBadge(byId("lab2-overall"), ok, ok ? "PASS (production_approved=false)" : "BLOCKED (" + (pRes.allowed ? gRes.code : pRes.code) + ")");
    var bore = byId("lab2-svg-bore");
    if (bore) { bore.setAttribute("cx", String(bx)); bore.setAttribute("cy", "60"); bore.setAttribute("r", String(bd / 2)); bore.setAttribute("class", gRes.allowed ? "ic-svg-cut-ok" : "ic-svg-cut-bad"); }
  }
  [l2St, l2X, l2D].forEach(function (el) { if (el) { el.addEventListener("input", updateLab2); el.addEventListener("change", updateLab2); } });
  root.querySelectorAll("[data-lab2-preset]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var m = btn.getAttribute("data-lab2-preset");
      l2St.value = m === "neg-a" ? "assumed" : "measured"; l2X.value = m === "neg-b" ? "42" : "90"; l2D.value = "28";
      updateLab2();
    });
  });

  function setLang(lang) {
    curLang = lang === "zh" ? "zh" : "en";
    root.setAttribute("data-lang", curLang);
    docEl.setAttribute("data-lang", curLang);
    docEl.lang = curLang === "zh" ? "zh-CN" : "en";
    langBtns.forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-lang-btn") === curLang)); });
    document.querySelectorAll("[data-en][data-zh]").forEach(function (el) { el.textContent = el.getAttribute("data-" + curLang); });
    document.querySelectorAll("[data-aria-en][data-aria-zh]").forEach(function (el) { el.setAttribute("aria-label", el.getAttribute("data-aria-" + curLang)); });
    document.querySelectorAll("img[data-caption-en][data-caption-zh]").forEach(function (el) { el.setAttribute("alt", el.getAttribute("data-caption-" + curLang)); });
    syncLightboxCaption(); updateLab1(); updateLab2();
  }
  langBtns.forEach(function (b) { b.addEventListener("click", function () { setLang(b.getAttribute("data-lang-btn")); }); });

  var initial = panels.findIndex(function (p) { return p && ("#" + p.id) === window.location.hash; });
  selectTab(Math.max(initial, 0)); setLang(curLang);
  root.classList.add("ic-enhanced");
  docEl.classList.add("ic-enhanced");
}());
