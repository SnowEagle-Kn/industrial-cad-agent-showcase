/* Clean-room deterministic compute core (classic non-ESM IIFE, zero DOM). */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) { module.exports = api; }
  root.CadShowcasePlayground = api;
}(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  var CRITERIA = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"], WEIGHTS = [20, 25, 15, 12, 10, 8, 10];
  var GATES = ["G1", "G2", "G3", "G4"], PASS_G = { PASS_CONCEPT: true, CONDITIONAL: true };
  var EPS = 1e-9, MAX_SCALAR = 1e12, MAX_COORD = 1e6, NEAR = 5;
  var IDENT_RE = /^[A-Za-z][A-Za-z0-9_]*$/, STATES = { measured: 1, derived: 1, assumed: 1, undefined: 1 };
  var rN = function (v, d) { var f = Math.pow(10, d), r = Math.round((v + (v >= 0 ? 1e-15 : -1e-15)) * f) / f; return Object.is(r, -0) ? 0 : r; };
  var bNum = function (v, lim) { return typeof v === "number" && Number.isFinite(v) && Math.abs(v) <= lim; };
  var errObj = function (st, code, detail) { return { status: st, allowed: false, code: code, detail: detail }; };

  function evaluateSensitivity128(candidates) {
    if (!candidates || typeof candidates !== "object" || Array.isArray(candidates)) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "candidates must be an object"); }
    var ids = Object.keys(candidates).sort(), eligible = [], scores = {}, ptsMap = {}, statuses = {};
    for (var i = 0; i < ids.length; i++) {
      var id = ids[i], spec = candidates[id] || {}, gates = spec.gates || {}, fail = false, inc = false;
      for (var g = 0; g < 4; g++) {
        var gv = gates[GATES[g]];
        if (gv === "FAIL") { fail = true; } else if (gv === "INCOMPLETE") { inc = true; }
        else if (!PASS_G[gv]) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Invalid gate on " + id); }
      }
      if (fail || inc) { statuses[id] = { eligible: false, gate_result: fail ? "FAIL" : "INCOMPLETE", total: null }; continue; }
      var src = spec.points || spec.cells || {}, pts = [], num0 = 0;
      for (var c = 0; c < 7; c++) {
        var raw = src[CRITERIA[c]], val = (raw && typeof raw === "object") ? raw.point : raw;
        if (!Number.isInteger(val) || val < 0 || val > 5) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Invalid score on " + id); }
        pts.push(val); num0 += WEIGHTS[c] * val;
      }
      eligible.push(id); ptsMap[id] = pts; scores[id] = num0 / 5.0;
      statuses[id] = { eligible: true, gate_result: "PASS_CONCEPT", total: rN(num0 / 5.0, 6) };
    }
    eligible.sort(function (a, b) {
      var da = 0, db = 0;
      for (var i2 = 0; i2 < 7; i2++) { da += WEIGHTS[i2] * ptsMap[a][i2]; db += WEIGHTS[i2] * ptsMap[b][i2]; }
      return db !== da ? db - da : (a < b ? -1 : 1);
    });
    if (eligible.length < 2) {
      return { status: "OK", code: "OK", eligible_ids: eligible, scores: scores, candidates: statuses, champion: null,
               leader: eligible[0] || null, runner_up: null, margin: null, flips: 0, flip: false, leader_wins: eligible.length ? 128 : 0,
               min_margin: null, max_margin: null, recommendation: eligible.length ? "CONDITIONAL_PREFERENCE" : "NO_RECOMMENDATION" };
    }
    var leader = eligible[0], runner = eligible[1], margin = scores[leader] - scores[runner];
    var flips = 0, wins = 0, minM = Infinity, maxM = -Infinity, maxShift = 0;
    for (var mask = 0; mask < 128; mask++) {
      var iw = [], sumIW = 0, num = {};
      for (var k = 0; k < 7; k++) { var w = WEIGHTS[k] * (((mask >> (6 - k)) & 1) ? 6 : 4); iw.push(w); sumIW += w; }
      for (var m = 0; m < 7; m++) { maxShift = Math.max(maxShift, Math.abs(iw[m] * 100.0 / sumIW - WEIGHTS[m]) / WEIGHTS[m]); }
      for (var e = 0; e < eligible.length; e++) {
        var cid = eligible[e], s = 0, p = ptsMap[cid];
        for (var j = 0; j < 7; j++) { s += iw[j] * p[j]; }
        num[cid] = s;
      }
      var order = eligible.slice().sort(function (a, b) { return num[b] !== num[a] ? num[b] - num[a] : (a < b ? -1 : 1); });
      if (order[0] === leader) { wins++; } if (order[0] !== leader || order[1] !== runner) { flips++; }
      var diff = (num[leader] - num[runner]) * 20.0 / sumIW; if (diff < minM) { minM = diff; } if (diff > maxM) { maxM = diff; }
    }
    var rec = margin === 0 ? "CO_RECOMMENDATION" : ((margin <= NEAR || flips > 0) ? "CONDITIONAL_PREFERENCE" : "ROBUST_RECOMMENDATION");
    return { status: "OK", code: "OK", eligible_ids: eligible, scores: scores, candidates: statuses,
             champion: rec === "ROBUST_RECOMMENDATION" ? leader : null, leader: leader, runner_up: runner,
             margin: rN(margin, 6), flips: flips, flip: flips > 0, leader_wins: wins,
             min_margin: rN(minM, 6), max_margin: rN(maxM, 6), max_relative_shift: maxShift, recommendation: rec };
  }

  function parseFormula(expr) {
    if (typeof expr !== "string") { throw { k: "IN", m: "Formula must be string" }; }
    var s = expr.trim(), toks = [], idx = 0;
    if (!s || s.length > 256) { throw { k: "FM", m: "Formula length out of bounds" }; }
    while (idx < s.length) {
      var ch = s[idx];
      if (/\s/.test(ch)) { idx++; continue; }
      if ("+-*/(),".indexOf(ch) >= 0) { if (ch === "*" && s[idx + 1] === "*") { throw { k: "FM", m: "Power disallowed" }; } toks.push({ t: ch }); idx++; continue; }
      var nm = s.slice(idx).match(/^(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/);
      if (nm) { var v = Number(nm[0]); if (!bNum(v, MAX_SCALAR)) { throw { k: "FM", m: "Literal bound" }; } toks.push({ t: "N", v: v }); idx += nm[0].length; continue; }
      var im = s.slice(idx).match(/^[A-Za-z][A-Za-z0-9_]*/);
      if (im) { toks.push({ t: "I", v: im[0] }); idx += im[0].length; continue; }
      throw { k: "FM", m: "Disallowed token" };
    }
    var pos = 0, nodes = 0, refs = {}, bump = function (d) { if (++nodes > 64 || d > 12) { throw { k: "FM", m: "AST limit" }; } };
    function pAdd(d) { var l = pMul(d + 1); while (pos < toks.length && (toks[pos].t === "+" || toks[pos].t === "-")) { bump(d); l = { op: toks[pos++].t, l: l, r: pMul(d + 1) }; } return l; }
    function pMul(d) { var l = pUn(d + 1); while (pos < toks.length && (toks[pos].t === "*" || toks[pos].t === "/")) { bump(d); l = { op: toks[pos++].t, l: l, r: pUn(d + 1) }; } return l; }
    function pUn(d) { if (pos < toks.length && (toks[pos].t === "+" || toks[pos].t === "-")) { bump(d); return { op: "U" + toks[pos++].t, x: pUn(d + 1) }; } return pAtom(d + 1); }
    function pAtom(d) {
      if (pos >= toks.length) { throw { k: "FM", m: "Unexpected EOF" }; }
      var tk = toks[pos++]; bump(d);
      if (tk.t === "N") { return { op: "N", v: tk.v }; }
      if (tk.t === "(") { var x = pAdd(d + 1); if (pos >= toks.length || toks[pos++].t !== ")") { throw { k: "FM", m: "Unclosed (" }; } return x; }
      if (tk.t === "I") {
        if (pos < toks.length && toks[pos].t === "(") {
          pos++; var args = [];
          if (pos < toks.length && toks[pos].t !== ")") { args.push(pAdd(d + 1)); while (pos < toks.length && toks[pos].t === ",") { pos++; args.push(pAdd(d + 1)); } }
          if (pos >= toks.length || toks[pos++].t !== ")") { throw { k: "FM", m: "Unclosed call" }; }
          if (((tk.v === "abs" || tk.v === "sqrt") && args.length === 1) || ((tk.v === "min" || tk.v === "max") && args.length >= 2 && args.length <= 8)) { return { op: "C", fn: tk.v, a: args }; }
          throw { k: "FM", m: "Unsupported call" };
        }
        refs[tk.v] = 1; return { op: "V", n: tk.v };
      }
      throw { k: "FM", m: "Unexpected token" };
    }
    var ast = pAdd(1); if (pos !== toks.length) { throw { k: "FM", m: "Trailing tokens" }; }
    return { ast: ast, refs: Object.keys(refs) };
  }

  function evalAst(n, sc) {
    var r;
    if (n.op === "N") { r = n.v; }
    else if (n.op === "V") { if (!Object.prototype.hasOwnProperty.call(sc, n.n)) { throw { k: "FM", m: "Unknown var" }; } r = sc[n.n]; }
    else if (n.op === "U+" || n.op === "U-") { r = evalAst(n.x, sc); r = n.op === "U+" ? r : -r; }
    else if (n.op === "C") {
      var vs = n.a.map(function (a) { return evalAst(a, sc); });
      if (n.fn === "sqrt" && vs[0] < 0) { throw { k: "FM", m: "sqrt < 0" }; }
      r = n.fn === "abs" ? Math.abs(vs[0]) : (n.fn === "sqrt" ? Math.sqrt(vs[0]) : (n.fn === "min" ? Math.min.apply(null, vs) : Math.max.apply(null, vs)));
    } else {
      var l = evalAst(n.l, sc), rt = evalAst(n.r, sc);
      if (n.op === "/" && rt === 0) { throw { k: "FM", m: "Div by zero" }; }
      r = n.op === "+" ? l + rt : (n.op === "-" ? l - rt : (n.op === "*" ? l * rt : l / rt));
    }
    if (!bNum(r, MAX_SCALAR)) { throw { k: "FM", m: "Bound 1e12 exceeded" }; }
    return r;
  }

  function evaluateParameterGate(parameters) {
    if (!Array.isArray(parameters) || parameters.length < 1 || parameters.length > 64) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "parameters must be 1..64"); }
    var seen = {}, res = {}, unv = {}, pend = {}, specs = [];
    try {
      for (var i = 0; i < parameters.length; i++) {
        var row = parameters[i];
        if (!row || typeof row !== "object" || !IDENT_RE.test(row.name || "") || seen[row.name] || !STATES[row.state]) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Bad param"); }
        var req = Object.prototype.hasOwnProperty.call(row, "required") ? row.required : true;
        if (typeof req !== "boolean") { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "required must be bool"); }
        seen[row.name] = 1; specs.push([row.name, row.state, req]);
        if (row.state === "measured") { if (!bNum(row.value, MAX_SCALAR)) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Bad value"); } res[row.name] = row.value; }
        else if (row.state === "derived") { pend[row.name] = parseFormula(row.formula); }
        else { if (row.value !== undefined && row.value !== null && !bNum(row.value, MAX_SCALAR)) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Bad value"); } unv[row.name] = 1; }
      }
      var pNames = Object.keys(pend);
      for (var j = 0; j < pNames.length; j++) { if (pend[pNames[j]].refs.some(function (x) { return !seen[x]; })) { return errObj("REJECTED", "PARAMETER_FORMULA_UNSUPPORTED", "Unknown variable"); } }
      while (Object.keys(pend).length) {
        var prog = false;
        Object.keys(pend).forEach(function (nm) {
          var it = pend[nm];
          if (it.refs.some(function (x) { return !!unv[x]; })) { unv[nm] = 1; delete pend[nm]; prog = true; }
          else if (it.refs.every(function (x) { return Object.prototype.hasOwnProperty.call(res, x); })) { res[nm] = evalAst(it.ast, res); delete pend[nm]; prog = true; }
        });
        if (!prog) { return errObj("REJECTED", "PARAMETER_FORMULA_UNSUPPORTED", "Circular dependency"); }
      }
    } catch (e) { return errObj(e && e.k === "IN" ? "INPUT_ERROR" : "REJECTED", e && e.k === "IN" ? "INVALID_INVOCATION" : "PARAMETER_FORMULA_UNSUPPORTED", (e && e.m) || "Unsupported"); }
    var counts = { GIVEN: 0, ASSUMED_PENDING: 0, OPEN: 0 }, blocking = [], items = [], rOut = {};
    Object.keys(res).sort().forEach(function (k) { rOut[k] = rN(res[k], 9); });
    specs.forEach(function (sp) {
      var gs = (sp[1] === "measured" || (sp[1] === "derived" && Object.prototype.hasOwnProperty.call(res, sp[0]))) ? "GIVEN" : (sp[1] === "assumed" ? "ASSUMED_PENDING" : "OPEN");
      counts[gs]++; if (sp[2] && gs !== "GIVEN") { blocking.push(sp[0]); }
      items.push({ name: sp[0], input_state: sp[1], gate_state: gs, required: sp[2], value: gs === "GIVEN" ? rOut[sp[0]] : null });
    });
    var ok = !blocking.length;
    return { status: ok ? "OK" : "REJECTED", allowed: ok, code: ok ? "OK" : "PARAMETERS_BLOCKING", resolved_values: rOut, counts_by_state: counts, blocking_parameters: blocking, items: items };
  }

  function ptSeg(p, a, b) {
    var dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy;
    if (l2 <= 0) { return Math.hypot(p[0] - a[0], p[1] - a[1]); }
    var t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2));
    return Math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy));
  }
  function segSeg(a, b, c, d) {
    var cr = function (o, u, v) { return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0]); };
    if (!(Math.max(a[0], b[0]) < Math.min(c[0], d[0]) - EPS || Math.max(c[0], d[0]) < Math.min(a[0], b[0]) - EPS ||
          Math.max(a[1], b[1]) < Math.min(c[1], d[1]) - EPS || Math.max(c[1], d[1]) < Math.min(a[1], b[1]) - EPS)) {
      var o1 = cr(a, b, c), o2 = cr(a, b, d), o3 = cr(c, d, a), o4 = cr(c, d, b);
      if (((o1 > EPS && o2 < -EPS) || (o1 < -EPS && o2 > EPS)) && ((o3 > EPS && o4 < -EPS) || (o3 < -EPS && o4 > EPS))) { return 0; }
    }
    return Math.min(ptSeg(a, c, d), ptSeg(b, c, d), ptSeg(c, a, b), ptSeg(d, a, b));
  }

  function evaluatePlate2D(geometry) {
    if (!geometry || typeof geometry !== "object" || !geometry.plate || !Array.isArray(geometry.cuts) || geometry.cuts.length > 128) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Invalid geometry_2d"); }
    var pl = geometry.plate, W = pl.width_mm, H = pl.height_mm, C = pl.chamfer_mm === undefined ? 0 : pl.chamfer_mm;
    var minE = pl.min_edge_clearance_mm === undefined ? 2.0 : pl.min_edge_clearance_mm, minW = pl.min_wall_mm === undefined ? 0.0 : pl.min_wall_mm;
    if (!bNum(W, MAX_COORD) || W <= 0 || !bNum(H, MAX_COORD) || H <= 0 || !bNum(C, MAX_COORD) || C < 0 || C >= Math.min(W, H) || !bNum(minE, MAX_COORD) || minE < 0 || !bNum(minW, MAX_COORD) || minW < 0) {
      return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Invalid plate bounds");
    }
    var cuts = [], seen = {};
    for (var i = 0; i < geometry.cuts.length; i++) {
      var ct = geometry.cuts[i];
      if (!ct || typeof ct !== "object" || typeof ct.id !== "string" || !ct.id.trim() || seen[ct.id]) { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Bad cut id"); }
      seen[ct.id] = 1;
      if (ct.kind === "hole" && bNum(ct.x, MAX_COORD) && bNum(ct.y, MAX_COORD) && bNum(ct.diameter_mm, MAX_COORD) && ct.diameter_mm > 0) { cuts.push([ct.id, "hole", [ct.x, ct.y], [ct.x, ct.y], ct.diameter_mm / 2]); }
      else if (ct.kind === "slot" && bNum(ct.x1, MAX_COORD) && bNum(ct.y1, MAX_COORD) && bNum(ct.x2, MAX_COORD) && bNum(ct.y2, MAX_COORD) && bNum(ct.width_mm, MAX_COORD) && ct.width_mm > 0) { cuts.push([ct.id, "slot", [ct.x1, ct.y1], [ct.x2, ct.y2], ct.width_mm / 2]); }
      else { return errObj("INPUT_ERROR", "INVALID_INVOCATION", "Bad cut geometry"); }
    }
    var vs = C > 0 ? [[0, 0], [W, 0], [W, H - C], [W - C, H], [0, H]] : [[0, 0], [W, 0], [W, H], [0, H]];
    var es = vs.map(function (v, idx) { return [v, vs[(idx + 1) % vs.length]]; }), ov = [], ev = [], minCut = Infinity, minEG = Infinity, worstOv = Infinity;
    for (var a = 0; a < cuts.length; a++) {
      for (var b = a + 1; b < cuts.length; b++) {
        var gap = segSeg(cuts[a][2], cuts[a][3], cuts[b][2], cuts[b][3]) - (cuts[a][4] + cuts[b][4]);
        if (gap < minCut) { minCut = gap; }
        if (gap < minW - EPS) { if (gap < worstOv) { worstOv = gap; } ov.push({ pair: [cuts[a][0], cuts[b][0]], clearance_mm: rN(gap, 6), min_wall_mm: rN(minW, 6) }); }
      }
      var pts = cuts[a][1] === "hole" ? [cuts[a][2]] : [cuts[a][2], cuts[a][3]], out = false, best = Infinity;
      for (var p = 0; p < pts.length; p++) {
        var pt = pts[p], dist = Infinity;
        for (var e = 0; e < es.length; e++) { dist = Math.min(dist, ptSeg(pt, es[e][0], es[e][1])); }
        var ins = pt[0] >= -EPS && pt[0] <= W + EPS && pt[1] >= -EPS && pt[1] <= H + EPS && (C <= 0 || pt[0] + pt[1] <= W + H - C + EPS);
        if (!ins) { out = true; } best = Math.min(best, (ins ? dist : -dist) - cuts[a][4]);
      }
      if (best < minEG) { minEG = best; }
      if (out || best < minE - EPS) { ev.push({ cut_id: cuts[a][0], clearance_mm: rN(best, 6), min_edge_clearance_mm: rN(minE, 6), outside_plate: out }); }
    }
    var code = ov.length ? "CUT_OVERLAP" : (ev.length ? "EDGE_CLEARANCE_VIOLATION" : "OK");
    return { status: code === "OK" ? "OK" : "REJECTED", allowed: code === "OK", code: code, cut_count: cuts.length,
             min_cut_clearance_mm: cuts.length >= 2 ? rN(minCut, 6) : null, min_edge_clearance_mm: cuts.length >= 1 ? rN(minEG, 6) : null,
             worst_overlap_mm: ov.length ? rN(worstOv, 6) : null, overlaps: ov, edge_violations: ev };
  }

  return { CRITERIA: CRITERIA, WEIGHTS: WEIGHTS, GATES: GATES, EPS: EPS, MAX_SCALAR_MAGNITUDE: MAX_SCALAR,
           evaluateSensitivity128: evaluateSensitivity128, evaluateParameterGate: evaluateParameterGate, evaluatePlate2D: evaluatePlate2D };
}));
