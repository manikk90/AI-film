"""Script checks on the SYNTHETIC worked example in studio/templates/examples (invented, not a film)."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "studio"))
import script_check as C  # noqa: E402

EX = REPO / "studio/templates/examples"
TPL = REPO / "studio/templates"


def txt(name):
    return (EX / name).read_text(encoding="utf-8")


class ExampleTest(unittest.TestCase):
    def setUp(self):
        self.lock = C.read_lock(txt("dialogue-lock.md"))

    def test_worked_example_passes_every_check(self):
        self.assertEqual(C.check_topic(txt("TOPIC_LOCK.md")), [])
        self.assertEqual(C.check_human(txt("STORY_v1.md"), txt("TOPIC_LOCK.md"), 20), [])
        self.assertEqual(C.check_vo(txt("VO_SCRIPT.md"), self.lock), [])
        self.assertEqual(C.check_ai(txt("AI_SCRIPT.md"), self.lock), [])

    def test_lock_is_the_box_line_by_line(self):
        self.assertEqual(C.lock_text(txt("STORY_v1.md")), txt("dialogue-lock.md"))
        self.assertEqual(len(self.lock), 3)

    def test_templates_fail_until_filled(self):
        self.assertTrue(C.check_topic((TPL / "TOPIC_LOCK.md").read_text(encoding="utf-8")))
        self.assertTrue(C.check_ai((TPL / "AI_SCRIPT.md").read_text(encoding="utf-8")))


class HumanBoxTest(unittest.TestCase):
    def story(self, box_lines, extra=""):
        base = txt("STORY_v1.md")
        start = base.index("```text")
        end = base.index("```", start + 3)
        return base[:start] + "```text\n" + "\n".join(box_lines) + "\n" + base[end:] + extra

    def test_fiction_must_be_said_outright(self):
        import re
        lock = txt("TOPIC_LOCK.md")
        with_facts = lambda body: re.sub(r"(## Locked facts\n)(.*?)(?=\n## )", lambda m: m.group(1) + body + "\n", lock, flags=re.S)
        self.assertEqual(C.check_topic(with_facts("None. Pure fiction; the film states nothing as fact.")), [])
        for body in ("None.", "No facts yet", "Mostly none. Pure fiction"):
            self.assertTrue(C.check_topic(with_facts(body)), body)

    def test_tags_directions_numbering_and_em_dash_inside_the_box_are_flagged(self):
        p = C.check_human(self.story(["[whispers] मीरा अकेली थी।", "(pause)", "L3: आग धीमी थी।", "| table |", "आग — धीमी"]))
        joined = "\n".join(p)
        for want in ("audio tag", "stage direction", "not a spoken line", "em dash"):
            self.assertIn(want, joined)

    def test_banned_opener_is_flagged(self):
        p = C.check_human(self.story(["Kya aap jaante hain ki आवा क्या है?"]))
        self.assertTrue(any("banned phrase" in x for x in p), p)

    def test_unexplained_must_explain_term_is_flagged(self):
        p = C.check_human(self.story(["मीरा ने घड़े पकाए।"]), txt("TOPIC_LOCK.md"))
        self.assertTrue(any("'आवा' never appears" in x for x in p), p)

    def test_box_must_be_single_and_under_script(self):
        with self.assertRaises(C.Bad):
            C.check_human(txt("STORY_v1.md") + "\n```text\nदूसरा बॉक्स\n```\n")
        moved = txt("STORY_v1.md").replace("## Script", "## Draft")
        with self.assertRaises(C.Bad):
            C.check_human(moved)

    def test_speed_limit(self):
        p = C.check_human(txt("STORY_v1.md"), seconds=10)
        self.assertTrue(any("over 2.5" in x for x in p), p)


class VoTest(unittest.TestCase):
    def test_changed_word_fails_tags_only_passes(self):
        lock = C.read_lock(txt("dialogue-lock.md"))
        bad = txt("VO_SCRIPT.md").replace("दस घड़े", "बारह घड़े")
        p = C.check_vo(bad, lock)
        self.assertTrue(any("VO L1" in x for x in p), p)
        more_tags = txt("VO_SCRIPT.md").replace("उसने आवा", "[serious] उसने आवा")
        self.assertEqual(C.check_vo(more_tags, lock), [])


class AiScriptTest(unittest.TestCase):
    def setUp(self):
        self.lock = C.read_lock(txt("dialogue-lock.md"))
        self.ai = txt("AI_SCRIPT.md")

    def probs(self, text):
        return "\n".join(C.check_ai(text, self.lock))

    def test_descriptor_must_be_repeated_word_for_word(self):
        bad = self.ai.replace("faded indigo cotton ghagra, mustard kurti with rolled sleeves, maroon odhni tied at the waist, two thin silver bangles on her right wrist, barefoot, kneeling",
                              "a girl in a skirt, kneeling")
        self.assertIn("SH_003.prompt: the CHAR_01 descriptor is not repeated", self.probs(bad))

    def test_vague_words_and_open_values_are_flagged(self):
        bad = self.ai.replace("- composition: kiln mound fills", "- composition: a beautiful cinematic view, kiln mound fills")
        bad = bad.replace("- sfx: a sharp crack, then silence", "- sfx: ASK")
        p = self.probs(bad)
        self.assertIn("vague word 'beautiful'", p)
        self.assertIn("vague word 'cinematic'", p)
        self.assertIn("SH_003.sfx: still open", p)

    def test_undeclared_and_undefined_entities(self):
        bad = self.ai.replace("- refs: LOC_01\n", "- refs: LOC_01, CHAR_09\n")
        bad = bad.replace("- continuity: kiln shape as in SH_001", "- continuity: kiln shape as in SH_001, PROP_01 hidden")
        p = self.probs(bad)
        self.assertIn("ref CHAR_09 is not defined", p)
        self.assertIn("PROP_01 is mentioned but not in refs", p)

    def test_hex_kelvin_lens_and_time_order(self):
        bad = self.ai.replace("wheatish brown #9C6B4A", "wheatish brown")
        bad = bad.replace("1900 K orange, the only key; faint starlight from above, 8000 K, as fill", "orange, the only key; faint starlight as fill")
        bad = bad.replace("- lens: 50 mm", "- lens: normal")
        bad = bad.replace("- time: 12.5-20.0", "- time: 11.0-20.0")
        p = self.probs(bad)
        for want in ("CHAR_01.skin: no hex", "LOC_01.light_sources: no colour temperature", "SH_002.lens: no focal length",
                     "SH_003.time: starts at 11.0"):
            self.assertIn(want, p)

    def test_every_locked_line_needs_a_shot_and_the_right_words(self):
        bad = self.ai.replace("- line: L2\n", "- line: none\n")
        p = self.probs(bad)
        self.assertIn("lock L2: no shot carries this line", p)
        bad = self.ai.replace('- vo: "चौदह साल की मीरा', '- vo: "पंद्रह साल की मीरा')
        self.assertIn("SH_001.vo: not the locked words of L1", self.probs(bad))


class WiringTest(unittest.TestCase):
    def test_the_two_script_rule_is_wired_into_the_agents_and_the_flow(self):
        def read(rel):
            return (REPO / rel).read_text(encoding="utf-8")
        for rel in (".claude/agents/writer.md", ".claude/skills/viral-studio/SKILL.md", "studio/WORKFLOW.md",
                    "studio/README.md", "AGENTS.md", "skills/ai-writer/SKILL.md"):
            with self.subTest(file=rel):
                self.assertIn("SCRIPT_FORMAT.md", read(rel))
        self.assertIn("script_check.py", read(".claude/skills/viral-studio/SKILL.md"))
        self.assertIn("AI_SCRIPT.md", read(".claude/agents/director.md"))
        self.assertIn("never Gate 1, the story, or Gate 3, the storyboard", read("AGENTS.md"))
        self.assertIn("2026-12-07 · owner · Lock the researched topic first", read("studio/LEARNINGS.md"))


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(REPO / "studio/script_check.py"), *args], capture_output=True, text=True)

    def test_exit_codes(self):
        self.assertEqual(self.run_cli("ai", str(EX / "AI_SCRIPT.md"), "--lock", str(EX / "dialogue-lock.md")).returncode, 0)
        self.assertEqual(self.run_cli("topic", str(TPL / "TOPIC_LOCK.md")).returncode, 1)
        self.assertEqual(self.run_cli("vo", str(EX / "VO_SCRIPT.md")).returncode, 2)          # no --lock
        self.assertEqual(self.run_cli("human", str(EX / "missing.md")).returncode, 2)
        with tempfile.TemporaryDirectory() as d:
            out = self.run_cli("lock", str(EX / "STORY_v1.md"))
            self.assertEqual(out.returncode, 0)
            p = pathlib.Path(d) / "lock.md"
            p.write_text(out.stdout, encoding="utf-8")
            self.assertEqual(self.run_cli("vo", str(EX / "VO_SCRIPT.md"), "--lock", str(p)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
