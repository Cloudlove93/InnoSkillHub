# -*- coding: utf-8 -*-
"""zujuan 脚本单元测试。运行：python scripts/test_zujuan.py"""
import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import blueprint_check as bc  # noqa: E402
import export_paper as ep  # noqa: E402
import paper_check as pc  # noqa: E402
import zujuan_common as zc  # noqa: E402

ROOT = HERE.parent
BP_FILE = ROOT / "examples" / "blueprint-sample.json"
PAPER_FILE = ROOT / "examples" / "paper-sample.json"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def run_main(fn, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fn(argv)
    return code, out.getvalue(), err.getvalue()


def codes(msgs):
    return " ".join(msgs)


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="zujuan_test_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, name, data):
        p = self.tmp / name
        if isinstance(data, str):
            p.write_text(data, encoding="utf-8")
        else:
            p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return p


# ---------------------------------------------------------------- common
class TestCommon(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(zc.normalize_difficulty("易"), "基础")
        self.assertEqual(zc.normalize_difficulty("中等难度"), "中档")
        self.assertEqual(zc.normalize_difficulty("较难"), "较难")

    def test_negation_not_hard(self):
        self.assertNotEqual(zc.normalize_difficulty("不难"), "较难")

    def test_type_kinds(self):
        self.assertTrue(zc.is_choice("单项选择题"))
        self.assertTrue(zc.is_subjective("解答题"))
        self.assertFalse(zc.is_subjective("填空题"))


# ---------------------------------------------------------------- blueprint
class TestBlueprint(TempDirCase):
    def base(self):
        return load(BP_FILE)

    def test_sample_clean(self):
        issues, _ = bc.check(self.base())
        self.assertEqual(issues["ERROR"], [])
        self.assertEqual(issues["WARN"], [])

    def test_gap_75_minutes_checked(self):
        bp = self.base()
        bp["duration_min"] = 75
        issues, _ = bc.check(bp)
        self.assertTrue(any("75 分钟" in w for w in issues["WARN"]))

    def test_short_quiz_checked(self):
        bp = self.base()
        bp["duration_min"] = 20
        bp["knowledge_points"][0]["cells"][0]["count"] = 20
        bp["total_score"] = 50 + 17 * 3
        issues, _ = bc.check(bp)
        self.assertTrue(any("20 分钟" in w for w in issues["WARN"]))

    def test_bad_count_no_crash(self):
        bp = self.base()
        bp["knowledge_points"][0]["cells"][0]["count"] = "2题"
        issues, _ = bc.check(bp)
        self.assertTrue(any("count" in e for e in issues["ERROR"]))

    def test_unknown_purpose(self):
        bp = self.base()
        bp["purpose"] = "final"
        issues, _ = bc.check(bp)
        self.assertTrue(any("purpose" in e for e in issues["ERROR"]))

    def test_bad_expected_ratio(self):
        bp = self.base()
        bp["expected_ratio"] = {"基础": 0.5, "中档": 0.3, "较难": 0.1}
        issues, _ = bc.check(bp)
        self.assertTrue(any("expected_ratio" in e for e in issues["ERROR"]))

    def test_bad_json_exit_2(self):
        p = self.write("bad.json", "{not json")
        code, _, err = run_main(bc.main, [str(p)])
        self.assertEqual(code, 2)
        self.assertIn("JSON", err)

    def test_main_ok(self):
        code, out, _ = run_main(bc.main, [str(BP_FILE)])
        self.assertEqual(code, 0, out)


# ---------------------------------------------------------------- paper
class TestPaper(TempDirCase):
    def setUp(self):
        super().setUp()
        self.bp = load(BP_FILE)
        self.paper = load(PAPER_FILE)

    def q(self, paper, no):
        for sec in paper["sections"]:
            for q in sec["questions"]:
                if q["no"] == no:
                    return sec, q
        raise KeyError(no)

    def check(self, paper):
        issues, _ = pc.check_paper(paper, self.bp)
        return issues

    def test_sample_clean(self):
        issues = self.check(self.paper)
        self.assertEqual(issues["ERROR"], [], issues["ERROR"])
        self.assertEqual(issues["WARN"], [], issues["WARN"])

    def test_E1_total(self):
        p = copy.deepcopy(self.paper)
        p["total_score"] = 60
        self.assertIn("[E1]", codes(self.check(p)["ERROR"]))

    def test_E2_count(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 3)
        q["kp"] = "二次根式的乘除"
        self.assertIn("[E2]", codes(self.check(p)["ERROR"]))

    def test_E3_score(self):
        p = copy.deepcopy(self.paper)
        _, q1 = self.q(p, 1)
        _, q2 = self.q(p, 2)
        q1["score"], q2["score"] = 4, 2
        self.assertIn("[E3]", codes(self.check(p)["ERROR"]))

    def test_E4_choice_answer_invalid(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 1)
        q["answer"] = "E"
        self.assertIn("[E4]", codes(self.check(p)["ERROR"]))

    def test_E4_fill_answer_missing(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 9)
        q["answer"] = ""
        self.assertIn("[E4]", codes(self.check(p)["ERROR"]))

    def test_E5_rubric_sum(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 12)
        q["rubric"][0]["score"] = 2
        self.assertIn("[E5]", codes(self.check(p)["ERROR"]))

    def test_E6_numbering(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 13)
        q["no"] = 15
        self.assertIn("[E6]", codes(self.check(p)["ERROR"]))

    def test_E7_unknown_kp(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 4)
        q["kp"] = "勾股定理"
        self.assertIn("[E7]", codes(self.check(p)["ERROR"]))

    def test_E8_bad_field(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 5)
        q["score"] = "三分"
        self.assertIn("[E8]", codes(self.check(p)["ERROR"]))

    def test_W1_letter_share(self):
        p = copy.deepcopy(self.paper)
        for no in (1, 3, 5, 7):
            _, q = self.q(p, no)
            q["answer"] = "B" if "B" in q["options"] else q["answer"]
        self.assertIn("[W1]", codes(self.check(p)["WARN"]))

    def test_W2_run(self):
        p = copy.deepcopy(self.paper)
        for no in (2, 3, 4, 5):
            _, q = self.q(p, no)
            q["answer"] = "A"
        self.assertIn("[W2]", codes(self.check(p)["WARN"]))

    def test_W3_duplicate_stem(self):
        p = copy.deepcopy(self.paper)
        _, q6 = self.q(p, 6)
        _, q7 = self.q(p, 7)
        q7["stem"] = q6["stem"]
        self.assertIn("[W3]", codes(self.check(p)["WARN"]))

    def test_W4_duplicate_option(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 4)
        q["options"]["B"] = "3"
        self.assertIn("[W4]", codes(self.check(p)["WARN"]))

    def test_W5_all_of_above(self):
        p = copy.deepcopy(self.paper)
        _, q = self.q(p, 8)
        q["options"]["D"] = "以上都不对"
        self.assertIn("[W5]", codes(self.check(p)["WARN"]))

    def test_main_missing_file(self):
        code, _, _ = run_main(pc.main, [str(self.tmp / "nope.json"), "--blueprint", str(BP_FILE)])
        self.assertEqual(code, 2)

    def test_main_ok(self):
        code, out, _ = run_main(pc.main, [str(PAPER_FILE), "--blueprint", str(BP_FILE)])
        self.assertEqual(code, 0, out)


# ---------------------------------------------------------------- export
class TestExport(TempDirCase):
    def run_export(self, *extra, paper=PAPER_FILE):
        out_dir = self.tmp / "out"
        argv = [str(paper), "--blueprint", str(BP_FILE), "--out", str(out_dir), *extra]
        code, out, err = run_main(ep.main, argv)
        return code, out, err, out_dir

    def test_text_mode_files(self):
        code, out, err, d = self.run_export("--format", "text")
        self.assertEqual(code, 0, out + err)
        for name in ("试卷.md", "参考答案与评分标准.md", "双向细目表.csv"):
            self.assertTrue((d / name).is_file(), name)

    def test_paper_has_no_answers(self):
        self.run_export("--format", "text")
        paper_text = (self.tmp / "out" / "试卷.md").read_text(encoding="utf-8")
        data = load(PAPER_FILE)
        for sec in data["sections"]:
            for q in sec["questions"]:
                if q.get("analysis"):
                    self.assertNotIn(q["analysis"], paper_text)
                for r in q.get("rubric", []):
                    self.assertNotIn(r["point"], paper_text)
        self.assertNotIn("答案", paper_text)

    def test_answer_file_complete(self):
        self.run_export("--format", "text")
        ans = (self.tmp / "out" / "参考答案与评分标准.md").read_text(encoding="utf-8")
        data = load(PAPER_FILE)
        for sec in data["sections"]:
            for q in sec["questions"]:
                self.assertIn(f"{q['no']}.", ans)
                self.assertIn(str(q["answer"]), ans)
                for r in q.get("rubric", []):
                    self.assertIn(r["point"], ans)

    def test_blueprint_csv_rows(self):
        self.run_export("--format", "text")
        text = (self.tmp / "out" / "双向细目表.csv").read_text(encoding="utf-8-sig")
        first_block = text.split("\n\n")[0].strip().splitlines()
        self.assertEqual(len(first_block), 13 + 1)

    def test_error_blocks_export(self):
        bad = load(PAPER_FILE)
        bad["total_score"] = 60
        p = self.write("bad-paper.json", bad)
        code, _, _, d = self.run_export("--format", "text", paper=p)
        self.assertEqual(code, 1)
        self.assertFalse(d.exists() and any(d.iterdir()))

    def test_force_exports_anyway(self):
        bad = load(PAPER_FILE)
        bad["total_score"] = 60
        p = self.write("bad-paper.json", bad)
        code, _, err, d = self.run_export("--format", "text", "--force", paper=p)
        self.assertEqual(code, 0)
        self.assertTrue((d / "试卷.md").is_file())
        self.assertIn("--force", err)

    def test_auto_degrades_without_docx(self):
        orig = ep._has_module
        ep._has_module = lambda name: name != "docx"
        try:
            code, out, err, d = self.run_export()
        finally:
            ep._has_module = orig
        self.assertEqual(code, 0, out + err)
        self.assertTrue((d / "试卷.md").is_file())
        self.assertIn("pip install python-docx", out)

    def test_office_missing_exit_3(self):
        orig = ep._has_module
        ep._has_module = lambda name: False
        try:
            code, out, err, _ = self.run_export("--format", "office")
        finally:
            ep._has_module = orig
        self.assertEqual(code, 3)
        self.assertIn("pip install", out + err)


if __name__ == "__main__":
    unittest.main(verbosity=1)
