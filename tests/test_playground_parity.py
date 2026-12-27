"""Verify JS playground_core.js, Python governance, and real eval-live CLI parity <= 1e-9 (T11)."""

from contextlib import redirect_stdout
import copy, io, json, os, shutil, subprocess, unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import cad_agent_showcase
from cad_agent_showcase import cli
from cad_agent_showcase.governance import geometry_probe_2d, parameter_bridge, scoring

REPO_ROOT = Path(cad_agent_showcase.__file__).resolve().parents[1]
JS_CORE = REPO_ROOT / "docs" / "showcase" / "playground_core.js"
LIVE_DIR = REPO_ROOT / "examples" / "live"
TOL = 1e-9
_RUNNER = (
    "const fs=require('fs'),c=require(process.argv[1]),inp=JSON.parse(fs.readFileSync(0,'utf8')),o={s:{},p:{},g:{}};"
    "for(const[k,v]of Object.entries(inp.s))o.s[k]=c.evaluateSensitivity128(v);"
    "for(const[k,v]of Object.entries(inp.p))o.p[k]=c.evaluateParameterGate(v);"
    "for(const[k,v]of Object.entries(inp.g))o.g[k]=c.evaluatePlate2D(v);"
    "process.stdout.write(JSON.stringify(o));"
)


def _eval_cli(payload):
    with TemporaryDirectory(prefix="parity-cli-") as tmp:
        p = Path(tmp) / "in.json"
        p.write_text(json.dumps(payload), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main(["eval-live", "--input", str(p)])
        return rc, json.loads(buf.getvalue())


def _auto_pairs(eligible, totals):
    out = []
    for i, a in enumerate(eligible):
        for b in eligible[i + 1:]:
            pa, pb = totals[a]["point"], totals[b]["point"]
            out.append({"left": a, "right": b, "verdict": "TIE" if pa == pb else ("LEFT" if pa > pb else "RIGHT")})
    return out


class PlaygroundParityTests(unittest.TestCase):
    def _run_node(self, batch):
        node = shutil.which("node")
        if node is None:
            if os.environ.get("CAD_SHOWCASE_REQUIRE_NODE") == "1":
                self.fail("Node.js is required when CAD_SHOWCASE_REQUIRE_NODE=1")
            self.skipTest("Node.js not available")
        p = subprocess.run([node, "-e", _RUNNER, str(JS_CORE)], input=json.dumps(batch), capture_output=True, text=True, encoding="utf-8", check=True, timeout=30)
        return json.loads(p.stdout)

    def test_t11_js_python_and_live_cli_parity(self):
        ev = json.loads((LIVE_DIR / "eval_sample.json").read_text(encoding="utf-8"))
        gt = json.loads((LIVE_DIR / "gate_sample.json").read_text(encoding="utf-8"))
        # All 72 Lab 1 slider/checkbox combinations (v1 in 0..5, v2 in 0..5, c04_fail in True/False)
        s_batch = {}
        for v1 in range(6):
            for v2 in range(6):
                for c04_fail in (True, False):
                    c = copy.deepcopy(ev["candidates"])
                    c["C01"]["cells"]["C1"]["point"] = v1
                    c["C02"]["cells"]["C2"]["point"] = v2
                    c["C04"]["gates"]["G2"] = "FAIL" if c04_fail else "PASS_CONCEPT"
                    c["C04"]["gates"]["G3"] = "PASS_CONCEPT"
                    s_batch[f"l1_{v1}_{v2}_{int(c04_fail)}"] = c

        neg_a = copy.deepcopy(gt["parameters"])
        for r in neg_a:
            if r["name"] == "thickness": r["state"] = "assumed"
        sq20 = [{"name": "p0", "state": "measured", "value": 2.0}] + [{"name": f"p{i}", "state": "derived", "formula": f"p{i-1}*p{i-1}"} for i in range(1, 21)]
        gp = gt["geometry_2d"]
        gnb = copy.deepcopy(gp); gnb["cuts"][0]["x"] = 42.0
        gtan = copy.deepcopy(gp); gtan["plate"]["min_wall_mm"] = 0.0; gtan["cuts"][0]["x"] = 50.0
        gcol = {"plate": {"width_mm": 180.0, "height_mm": 120.0, "chamfer_mm": 0.0, "min_edge_clearance_mm": 2.0, "min_wall_mm": 2.0},
                "cuts": [{"id": "s1", "kind": "slot", "x1": 20.0, "y1": 60.0, "x2": 50.0, "y2": 60.0, "width_mm": 10.0},
                         {"id": "s2", "kind": "slot", "x1": 70.0, "y1": 60.0, "x2": 100.0, "y2": 60.0, "width_mm": 10.0}]}
        gch = {"plate": {"width_mm": 180.0, "height_mm": 120.0, "chamfer_mm": 20.0, "min_edge_clearance_mm": 2.0, "min_wall_mm": 0.0},
               "cuts": [{"id": "ch", "kind": "hole", "x": 168.0, "y": 108.0, "diameter_mm": 10.0}]}
        gdu = copy.deepcopy(gp); gdu["cuts"][0]["x"] = 12.0
        gnw = copy.deepcopy(gnb); gnw["plate"]["min_wall_mm"] = -10.0

        js = self._run_node({"s": s_batch, "p": {"pos": gt["parameters"], "neg_a": neg_a, "sq20": sq20},
                             "g": {"pos": gp, "neg_b": gnb, "tan": gtan, "col": gcol, "ch": gch, "du": gdu, "nw": gnw}})

        # 72/72 Lab 1 exact parity (flips, leader, runner_up, recommendation, champion, scores <= 1e-9)
        for key, cands in s_batch.items():
            sp = scoring.score_spec({"candidates": cands})
            pyp = scoring.perturb({cid: {c: cands[cid]["cells"][c]["point"] for c in scoring.CRITERIA} for cid in sp["eligible_ids"]})
            rk = scoring.check_ranking(sp["eligible_ids"], sp["totals"], _auto_pairs(sp["eligible_ids"], sp["totals"]), perturbation=pyp)
            jr = js["s"][key]
            self.assertEqual((jr["flips"], jr["flip"], jr["leader"], jr["runner_up"], jr["recommendation"], jr["champion"]),
                             (pyp["leader_runner_flipped_combinations"], pyp["flip"], pyp["base_leader"], pyp["base_runner_up"], rk["recommendation"]["category"], rk["champion"]), key)
            self.assertLessEqual(abs(jr["max_relative_shift"] - pyp["max_relative_shift"]), TOL)
            for cid in sp["eligible_ids"]:
                self.assertLessEqual(abs(jr["scores"][cid] - sp["totals"][cid]["point"]), TOL)
        # Real eval-live CLI vs real Node JS on positive (0 flips) and 1-flip counterexample (C01.C1=0, C02.C2=3)
        for key, cands, claimed in (("l1_5_4_1", s_batch["l1_5_4_1"], "C01"), ("l1_0_3_1", s_batch["l1_0_3_1"], None)):
            sp = scoring.score_spec({"candidates": cands})
            pay = {"candidates": cands, "pairs": _auto_pairs(sp["eligible_ids"], sp["totals"])}
            if claimed is not None: pay["claimed_champion"] = claimed
            rc, env = _eval_cli(pay); jr = js["s"][key]
            self.assertEqual((rc, env["data"]["perturbation"]["leader_runner_flipped_combinations"], env["data"]["ranking"]["recommendation"]["category"], env["data"]["ranking"]["champion"]),
                             (0, jr["flips"], jr["recommendation"], jr["champion"]), key)
        self.assertEqual((js["s"]["l1_0_3_1"]["flips"], js["s"]["l1_0_3_1"]["recommendation"], js["s"]["l1_0_3_1"]["champion"]), (1, "CONDITIONAL_PREFERENCE", None))
        self.assertEqual(js["s"]["l1_4_5_1"]["flips"], 24)

        for key, params in (("pos", gt["parameters"]), ("neg_a", neg_a)):
            py = parameter_bridge.evaluate_parameters(params); jr = js["p"][key]
            self.assertEqual((jr["allowed"], jr["code"], jr["blocking_parameters"], jr["counts_by_state"]),
                             (py["allowed"], py["code"], py["blocking_parameters"], py["counts_by_state"]))
            for k, v in py["resolved_values"].items():
                self.assertLessEqual(abs(jr["resolved_values"][k] - v), TOL)
        with self.assertRaises(parameter_bridge.FormulaUnsupportedError):
            parameter_bridge.evaluate_parameters(sq20)
        self.assertEqual((js["p"]["sq20"]["status"], js["p"]["sq20"]["code"]), ("REJECTED", "PARAMETER_FORMULA_UNSUPPORTED"))

        for key, gm in (("pos", gp), ("neg_b", gnb), ("tan", gtan), ("col", gcol), ("ch", gch), ("du", gdu)):
            py = geometry_probe_2d.evaluate_geometry_2d(gm); jr = js["g"][key]
            self.assertEqual((jr["allowed"], jr["code"], len(jr["overlaps"]), len(jr["edge_violations"])),
                             (py["allowed"], py["code"], len(py["overlaps"]), len(py["edge_violations"])))
            for m in ("min_cut_clearance_mm", "min_edge_clearance_mm", "worst_overlap_mm"):
                self.assertIsNone(jr[m]) if py[m] is None else self.assertLessEqual(abs(jr[m] - py[m]), TOL)
        self.assertEqual((js["g"]["pos"]["min_cut_clearance_mm"], js["g"]["neg_b"]["worst_overlap_mm"], bool(js["g"]["du"]["overlaps"] and js["g"]["du"]["edge_violations"])), (40.0, -8.0, True))
        with self.assertRaises(geometry_probe_2d.GeometryInputError):
            geometry_probe_2d.evaluate_geometry_2d(gnw)
        self.assertEqual((js["g"]["nw"]["status"], js["g"]["nw"]["code"]), ("INPUT_ERROR", "INVALID_INVOCATION"))


if __name__ == "__main__":
    unittest.main()
