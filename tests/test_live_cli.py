"""Adversarial and contract tests for eval-live, gate-live, and envelope v1 (T03-T09)."""

from contextlib import redirect_stdout
import copy, io, json, os, subprocess, sys, unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import cad_agent_showcase
from cad_agent_showcase import cli
from cad_agent_showcase.contracts import (
    CODE_CUT_OVERLAP, CODE_EDGE_CLEARANCE_VIOLATION, CODE_OK, CODE_PARAMETER_FORMULA_UNSUPPORTED,
    CODE_PARAMETERS_BLOCKING, CODE_RANKING_CONFLICT, CODE_USER_REJECTED, ENGINE_GOVERNANCE,
    ENGINE_NAME, EVIDENCE_LOCAL_COMPUTE, EVIDENCE_REPLAY, MODE_LIVE_GOVERNANCE, MODE_REPLAY,
    STATUS_INPUT_ERROR, STATUS_OK, STATUS_REJECTED, make_envelope, validate_envelope,
)

REPO_ROOT = Path(cad_agent_showcase.__file__).resolve().parents[1]
LIVE_DIR = REPO_ROOT / "examples" / "live"
FLAGS = ("verified_truth", "engineering_approval", "can_enter_p2", "production_approved", "manufacturing_release")


def _run_live(cmd, payload_or_text):
    with TemporaryDirectory(prefix="live-cli-") as tmp:
        path = Path(tmp) / "in.json"
        path.write_text(payload_or_text if isinstance(payload_or_text, str) else json.dumps(payload_or_text), encoding="utf-8")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli.main([cmd, "--input", str(path)])
        return rc, json.loads(buf.getvalue())


def _run_subproc(args):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "CAD_SHOWCASE_FAIL_ENGINE")}
    env["PYTHONNOUSERSITE"] = "1"
    p = subprocess.run([sys.executable, "-m", "cad_agent_showcase"] + list(args), cwd=str(REPO_ROOT), env=env, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, json.loads(p.stdout), p.stderr


class LiveCliTests(unittest.TestCase):
    def _flags_false(self, env):
        for flag in FLAGS:
            self.assertIs(env[flag], False, flag)

    def test_t03_envelope_modes_and_flags(self):
        kw = dict(command="demo concept", entry="CONCEPT_CAD", task_id="T1", revision=1, input_digest="a" * 64, status=STATUS_OK, code=CODE_OK)
        rep, live = make_envelope(**kw), make_envelope(**{**kw, "command": "eval-live", "mode": MODE_LIVE_GOVERNANCE})
        self.assertEqual((validate_envelope(rep), validate_envelope(live)), ([], []))
        for m, e, ev in ((MODE_LIVE_GOVERNANCE, ENGINE_NAME, EVIDENCE_LOCAL_COMPUTE), (MODE_LIVE_GOVERNANCE, ENGINE_GOVERNANCE, EVIDENCE_REPLAY), (MODE_REPLAY, ENGINE_GOVERNANCE, EVIDENCE_REPLAY)):
            self.assertIn("MODE_ENGINE_EVIDENCE_MISMATCH", validate_envelope(dict(live, mode=m, engine=e, evidence_type=ev)))
        for flag in FLAGS:
            for env in (rep, live):
                self.assertIn(f"{flag.upper()}_NOT_FALSE", validate_envelope(dict(env, **{flag: True})))
        no_p2 = dict(live); no_p2.pop("can_enter_p2")
        self.assertIn("MISSING_CAN_ENTER_P2", validate_envelope(no_p2))

    def test_t04_t05_eval_live_positive_categories_conflict_and_bad_inputs(self):
        rc, env, err = _run_subproc(["eval-live", "--input", str(LIVE_DIR / "eval_sample.json")])
        self.assertEqual((rc, err, env["mode"], env["engine"], env["evidence_type"]), (0, "", MODE_LIVE_GOVERNANCE, ENGINE_GOVERNANCE, EVIDENCE_LOCAL_COMPUTE))
        self.assertEqual((env["data"]["perturbation"]["raw_combinations"], env["data"]["ranking"]["champion"]), (128, "C01"))
        self._flags_false(env)

        base = json.loads((LIVE_DIR / "eval_sample.json").read_text(encoding="utf-8"))
        c_int = copy.deepcopy(base); c_int["candidates"]["C01"]["cells"]["C1"] = {"interval": [2, 5]}; c_int.pop("claimed_champion")
        c_unr = copy.deepcopy(base); c_unr["candidates"]["C01"]["cells"]["C5"] = {"status": "UNRESOLVED"}; c_unr.pop("claimed_champion")
        c_tie = copy.deepcopy(base); c_tie["candidates"]["C02"]["cells"] = copy.deepcopy(c_tie["candidates"]["C01"]["cells"]); c_tie["pairs"] = [{"left": "C01", "right": "C02", "verdict": "TIE"}]; c_tie.pop("claimed_champion")
        c_no = copy.deepcopy(base); [c["gates"].__setitem__("G2", "FAIL") for c in c_no["candidates"].values()]; c_no["pairs"] = []; c_no.pop("claimed_champion")
        c_flip1 = copy.deepcopy(base); c_flip1["candidates"]["C01"]["cells"]["C1"] = {"point": 0}; c_flip1["candidates"]["C02"]["cells"]["C2"] = {"point": 3}; c_flip1["pairs"] = [{"left": "C01", "right": "C02", "verdict": "RIGHT"}]; c_flip1.pop("claimed_champion")
        c_flip1_deg = copy.deepcopy(c_flip1); c_flip1_deg["candidates"]["C01"]["cells"]["C1"] = {"interval": [0, 0]}
        for lbl, pay, cat in (("interval", c_int, "CO_RECOMMENDATION"), ("unresolved", c_unr, "CONDITIONAL_PREFERENCE"), ("tie", c_tie, "CO_RECOMMENDATION"), ("no_elig", c_no, "NO_RECOMMENDATION"), ("flip1", c_flip1, "CONDITIONAL_PREFERENCE"), ("flip1_deg", c_flip1_deg, "CONDITIONAL_PREFERENCE")):
            with self.subTest(cat=lbl):
                r2, e2 = _run_live("eval-live", pay)
                self.assertEqual((r2, e2["data"]["ranking"]["recommendation"]["category"], e2["data"]["ranking"]["champion"]), (0, cat, None))
                if lbl in ("flip1", "flip1_deg"):
                    self.assertEqual((e2["data"]["perturbation"]["raw_combinations"], e2["data"]["perturbation"]["leader_runner_flipped_combinations"]), (128, 1))
                self._flags_false(e2)

        conf = copy.deepcopy(base); conf["pairs"] = [{"left": "C01", "right": "C02", "verdict": "RIGHT"}]
        rc_c, env_c = _run_live("eval-live", conf)
        self.assertEqual((rc_c, env_c["status"], env_c["code"]), (1, STATUS_REJECTED, CODE_RANKING_CONFLICT))

        b_inv = copy.deepcopy(base); b_inv["candidates"]["C01"]["cells"]["C1"] = {"interval": [4, 2]}
        b_hi = copy.deepcopy(base); b_hi["candidates"]["C01"]["cells"]["C1"] = {"point": 6}
        b_flt = copy.deepcopy(base); b_flt["candidates"]["C01"]["cells"]["C1"] = {"point": 3.5}
        b_g4 = copy.deepcopy(base); b_g4["candidates"]["C01"]["gates"].pop("G4")
        for lbl, item in (("oversize", " " * 262145 + "{}"), ("inf", json.dumps(base).replace('"point": 5', '"point": 1e309', 1)), ("inv", b_inv), ("score6", b_hi), ("float35", b_flt), ("no_g4", b_g4)):
            with self.subTest(bad_eval=lbl):
                rb, eb = _run_live("eval-live", item)
                self.assertEqual((rb, eb["status"]), (2, STATUS_INPUT_ERROR))
                self.assertTrue(eb["errors"][0]["detail"] and eb["errors"][0]["detail"].isascii())

    def test_t06_t07_gate_live_stages_and_neg_a(self):
        rc, env, err = _run_subproc(["gate-live", "--input", str(LIVE_DIR / "gate_sample.json")])
        self.assertEqual((rc, err, env["data"]["all_three_stages_passed"]), (0, "", True))
        self.assertEqual({k: v["status"] for k, v in env["data"]["stages"].items()}, {"g1": "PASS", "parameters": "PASS", "geometry_2d": "PASS"})
        self._flags_false(env)

        s = json.loads((LIVE_DIR / "gate_sample.json").read_text(encoding="utf-8"))
        for active, pay in (("parameters", {"parameters": s["parameters"]}), ("geometry_2d", {"geometry_2d": s["geometry_2d"]}), ("g1", {"g1_decision": s["g1_decision"], "g1_items": s["g1_items"]})):
            with self.subTest(single=active):
                rs, es = _run_live("gate-live", pay)
                self.assertEqual((rs, es["data"]["all_three_stages_passed"]), (0, False))
                self.assertEqual({k: v["status"] for k, v in es["data"]["stages"].items()}, {k: ("PASS" if k == active else "NOT_RUN") for k in ("g1", "parameters", "geometry_2d")})
        for bad in ({}, {"g1_decision": "PROVIDED"}):
            self.assertEqual(_run_live("gate-live", bad)[0], 2)

        dec = copy.deepcopy(s); dec["g1_decision"] = "DECLINED"
        rd, ed = _run_live("gate-live", dec)
        self.assertEqual((rd, ed["code"], {k: v["status"] for k, v in ed["data"]["stages"].items()}), (1, CODE_USER_REJECTED, {"g1": "REJECTED", "parameters": "SKIPPED", "geometry_2d": "SKIPPED"}))
        for st in ("assumed", "undefined"):
            with self.subTest(neg_a=st):
                neg = copy.deepcopy(s)
                for row in neg["parameters"]:
                    if row["name"] == "thickness":
                        row["state"] = st
                        if st == "undefined": row.pop("value", None)
                rn, en = _run_live("gate-live", neg)
                self.assertEqual((rn, en["code"], en["data"]["stages"]["parameters"]["status"], en["data"]["stages"]["geometry_2d"]["status"]), (1, CODE_PARAMETERS_BLOCKING, "REJECTED", "SKIPPED"))

    def test_t08_t09_gate_live_ast_and_geometry_adversarial(self):
        sq = [{"name": "p0", "state": "measured", "value": 2.0}] + [{"name": f"p{i}", "state": "derived", "formula": f"p{i-1}*p{i-1}"} for i in range(1, 21)]
        for lbl, params in (
            ("import", [{"name": "a", "state": "measured", "value": 2}, {"name": "b", "state": "derived", "formula": "__import__('os').system('echo 1')"}]),
            ("div0", [{"name": "a", "state": "measured", "value": 2}, {"name": "b", "state": "derived", "formula": "a / 0"}]),
            ("pow", [{"name": "a", "state": "measured", "value": 2}, {"name": "b", "state": "derived", "formula": "a ** 999"}]),
            ("cycle", [{"name": "a", "state": "derived", "formula": "b + 1"}, {"name": "b", "state": "derived", "formula": "a + 1"}]),
            ("missing", [{"name": "a", "state": "derived", "formula": "ghost + 1"}]),
            ("arity", [{"name": "a", "state": "measured", "value": 4}, {"name": "b", "state": "derived", "formula": "sqrt(a, 2)"}]),
            ("sq20", sq),
        ):
            with self.subTest(ast=lbl):
                r, e = _run_live("gate-live", {"parameters": params})
                self.assertEqual((r, e["code"]), (1, CODE_PARAMETER_FORMULA_UNSUPPORTED))
        for lbl, pay in (("bool", {"parameters": [{"name": "a", "state": "measured", "value": True}]}), ("inf", '{"parameters":[{"name":"a","state":"measured","value":1e309}]}'), ("dup", {"parameters": [{"name": "a", "state": "measured", "value": 1}, {"name": "a", "state": "measured", "value": 2}]})):
            with self.subTest(bad_p=lbl):
                r, e = _run_live("gate-live", pay)
                self.assertEqual((r, e["status"]), (2, STATUS_INPUT_ERROR))

        g = json.loads((LIVE_DIR / "gate_sample.json").read_text(encoding="utf-8"))["geometry_2d"]
        nb = copy.deepcopy(g); nb["cuts"][0]["x"] = 42.0
        r, e = _run_live("gate-live", {"geometry_2d": nb})
        self.assertEqual((r, e["code"], e["data"]["stages"]["geometry_2d"]["worst_overlap_mm"]), (1, CODE_CUT_OVERLAP, -8.0))
        tan = copy.deepcopy(g); tan["plate"]["min_wall_mm"] = 0.0; tan["cuts"][0]["x"] = 50.0
        rt, et = _run_live("gate-live", {"geometry_2d": tan})
        self.assertEqual((rt, et["data"]["stages"]["geometry_2d"]["min_cut_clearance_mm"]), (0, 0.0))
        ed = copy.deepcopy(g); ed["cuts"] = [{**g["cuts"][0], "x": 10.0}]
        self.assertEqual((_run_live("gate-live", {"geometry_2d": ed})[0], _run_live("gate-live", {"geometry_2d": ed})[1]["code"]), (1, CODE_EDGE_CLEARANCE_VIOLATION))
        du = copy.deepcopy(g); du["cuts"][0]["x"] = 12.0
        rdu, edu = _run_live("gate-live", {"geometry_2d": du})
        st_du = edu["data"]["stages"]["geometry_2d"]
        self.assertEqual((rdu, edu["code"], bool(st_du["overlaps"]), bool(st_du["edge_violations"])), (1, CODE_CUT_OVERLAP, True, True))
        for lbl, base_g, mut in (
            ("neg_wall", nb, lambda x: x["plate"].__setitem__("min_wall_mm", -10.0)),
            ("zero_dia", g, lambda x: x["cuts"][0].__setitem__("diameter_mm", 0.0)),
            ("neg_dia", g, lambda x: x["cuts"][0].__setitem__("diameter_mm", -5.0)),
            ("neg_slot", g, lambda x: x["cuts"][1].__setitem__("width_mm", -4.0)),
            ("neg_edge", g, lambda x: x["plate"].__setitem__("min_edge_clearance_mm", -1.0)),
            ("bad_chamfer", g, lambda x: x["plate"].__setitem__("chamfer_mm", 120.0)),
        ):
            with self.subTest(geom_err=lbl):
                bad_g = copy.deepcopy(base_g); mut(bad_g)
                ri, ei = _run_live("gate-live", {"geometry_2d": bad_g})
                self.assertEqual((ri, ei["status"]), (2, STATUS_INPUT_ERROR))


if __name__ == "__main__":
    unittest.main()
