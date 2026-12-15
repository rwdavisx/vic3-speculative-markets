"""Check the separate CMF patch against the actual installed parent GUIs.

Run: py -3 -B compatibility/cmf/test_build.py
Set CMF_MOD_ROOT to use a different CMF installation. Builds go only into a
temporary directory; both parents are hashed to detect accidental mutations.
These checks model GUI paths and handlers, not the game's rendering engine.
"""
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import re
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = Path(os.environ.get("SPEC_CMF_TEST_PARENT", ROOT / "mod"))
CMF = Path(os.environ.get("CMF_MOD_ROOT",
    "G:/SteamLibrary/steamapps/workshop/content/529340/3385002128"))
SPEC_GUI = Path("gui/information_panel_bar.gui")
CMF_GUI = Path("gui/com_gui_sidebar.gui")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def hashes(root):
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}


def type_block(text, name):
    """Extract a complete actual GUI type, respecting comments and strings."""
    matches = list(re.finditer(r"\btype\s+" + re.escape(name) + r"\s*=\s*\w+\s*\{", text))
    if len(matches) != 1:
        raise AssertionError(f"expected one {name} definition, found {len(matches)}")
    start = matches[0].start()
    opened = text.index("{", start)
    depth, quoted, comment, escaped = 0, False, False, False
    for index in range(opened, len(text)):
        char = text[index]
        if comment:
            comment = char != "\n"
        elif quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == "#":
            comment = True
        elif char == '"':
            quoted = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    raise AssertionError(f"unclosed {name} definition")


def normalized(text):
    return "\n".join(line.strip() for line in text.strip().splitlines())


def handlers(text):
    """Consecutive onclick lines are one actual button's action sequence."""
    line = r'[ \t]*onclick\s*=\s*"\[([^\n]+)\]"[ \t]*'
    groups = re.finditer(r"(?m)^" + line + r"(?:\n" + line + r")*", text)
    return [re.findall(line, match[0]) for match in groups]


def run_actions(actions, state):
    """Apply emitted handlers to a tiny UI state; reject unmodelled commands."""
    state = dict(state)
    for action in actions:
        clear = re.fullmatch(r"GetVariableSystem.Clear\('([^']+)'\)", action)
        toggle = re.fullmatch(r"GetVariableSystem.Toggle\('([^']+)'\)", action)
        if clear:
            state.pop(clear[1], None)
        elif toggle:
            if toggle[1] in state:
                state.pop(toggle[1])
            else:
                state[toggle[1]] = True
        elif action == "InformationPanelBar.ClosePanel":
            state["native"] = False
        elif action == "MapListPanelManager.CloseCurrentPanel":
            state["ledger"] = False
        elif action == "GetVariableSystem.Set('com_open_window', Scope.GetFlagName)":
            state["com_open_window"] = "selected_cmf_window"
        elif action == "ScriptedGui.Execute(GuiScope.SetRoot(Country.MakeScope).End)":
            state["at_execute"] = dict(state)
        else:
            raise AssertionError(f"unmodelled click action: {action}")
    return state


class CompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for path in (SPEC / SPEC_GUI, CMF / CMF_GUI):
            if not path.is_file():
                raise unittest.SkipTest(f"parent GUI unavailable: {path}")
        module = importlib.util.spec_from_file_location("cmf_compat_builder", HERE / "build.py")
        cls.builder = importlib.util.module_from_spec(module)
        module.loader.exec_module(cls.builder)
        cls.spec = read(SPEC / SPEC_GUI)
        cls.cmf = read(CMF / CMF_GUI)
        cls.before = {"spec": hashes(SPEC), "cmf": hashes(CMF)}
        cls.temp = tempfile.TemporaryDirectory(prefix="spec-cmf-regression-")
        cls.out = Path(cls.temp.name) / "patch"
        cls.manifest = cls.builder.build(SPEC, CMF, cls.out)
        cls.merged = read(cls.out / CMF_GUI)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_both_parent_orders_have_exactly_one_sidebar_definition(self):
        for parents in ((SPEC, CMF), (CMF, SPEC)):
            with self.subTest(parents=tuple(str(p) for p in parents)):
                effective = {}
                for root in (*parents, self.out):
                    effective.update({path.relative_to(root).as_posix(): read(path)
                                      for path in (root / "gui").rglob("*.gui")})
                definitions = [(path, match.start()) for path, text in effective.items()
                               for match in re.finditer(r"\btype\s+information_panel_bar\s*=", text)]
                self.assertEqual([path for path, _ in definitions], [CMF_GUI.as_posix()])
                self.assertNotRegex(effective[SPEC_GUI.as_posix()], r"\btype\s+\w+\s*=")

    def test_preserves_parents_layout_and_extension_types(self):
        def without_finance_filter(text, gui, count):
            # CMF 1.1.1 compatibility suppresses only the duplicate Finance button.
            # Require every intended guard, then check all remaining upstream bytes.
            shown = f"{gui}.IsShown(GuiScope.SetRoot(Country.MakeScope).End)"
            guard = f"And({shown}, Not(ObjectsEqual(Scope.GetFlagName, 'spec_finance_sgui')))"
            self.assertEqual(text.count(guard), count)
            self.assertEqual(text.count(shown), count)
            return text.replace(guard, shown)

        source_positions = re.findall(r"(?m)^@(\w+)\s*=\s*([^\n]+)", self.spec)
        merged_positions = re.findall(r"(?m)^@(\w+)\s*=\s*([^\n]+)", self.merged)
        self.assertEqual(merged_positions, source_positions)
        custom = without_finance_filter(type_block(self.merged, "custom_sidebar"),
                                        "GetScriptedGui(Scope.GetFlagName)", 4)
        self.assertEqual(normalized(custom),
                         normalized(type_block(self.cmf, "custom_sidebar")))
        for name in re.findall(r"\btype\s+(\w+)\s*=", self.spec):
            if name != "information_panel_bar":
                with self.subTest(helper=name):
                    self.assertEqual(normalized(type_block(self.merged, name)),
                                     normalized(type_block(self.spec, name)))
        self.assertEqual(len(re.findall(r"(?m)^\s*custom_sidebar\s*=\s*\{\s*\}", self.merged)), 1)
        finance = self.merged
        if "spec_finance_host = {}" in self.spec:
            self.assertEqual(self.merged.count("spec_finance_host = {}"), 1)
            self.assertNotIn("spec_finance_window = {}", self.merged)
            self.assertNotIn("spec_finance_navigation_guard = {}", self.merged)
            host = Path("gui/spec_finance_host.gui")
            self.assertFalse((self.out / host).exists())
            finance = type_block(read(SPEC / host), "spec_finance_host")
        self.assertEqual(finance.count("spec_finance_window = {}"), 1)
        self.assertEqual(finance.count("spec_finance_navigation_guard = {}"), 1)
        original_button = normalized(type_block(self.cmf, "com_sidebar_button"))
        patched_button = without_finance_filter(type_block(self.merged, "com_sidebar_button"), "ScriptedGui", 1)
        patched_button = re.sub(r"(?m)^[ \t]*onclick = \"\[GetVariableSystem.Clear\('(spec_finance|spec_pick_slot)'\)\]\"\n", "", patched_button)
        self.assertEqual(normalized(patched_button), original_button)

    def test_framework_journal_inherits_finance_guard(self):
        builder = self.builder
        spec = read(SPEC / builder.SPEC_JOURNAL)
        if "spec_finance_yield_to_other_entry" not in spec:
            self.assertFalse((self.out / builder.CMF_JOURNAL).is_file())
            return
        original = read(CMF / builder.CMF_JOURNAL)
        merged = read(self.out / builder.CMF_JOURNAL)
        guard = re.search(r"\n\s*state = \{\s*name = spec_finance_yield_to_other_entry[^}]+\}", spec)[0]
        self.assertEqual(merged.count(guard), 1)
        self.assertEqual(merged.replace(guard, ""), original)

    def test_pure_merge_matches_written_sidebar(self):
        self.assertEqual(self.builder.merge_gui(self.spec, self.cmf), self.merged)

    def test_alert_clicks_preserve_both_parents(self):
        if not (SPEC / self.builder.SPEC_ALERT).is_file():
            self.skipTest("This SM version has no alert-row override")
        merged = read(self.out / self.builder.SPEC_ALERT)
        mask = read(self.out / self.builder.CMF_ALERT)
        self.assertNotIn("type topfrontend =", mask)
        plain, finance = merged.split("### ALERT BUTTON", 1)[1].split("button = {", 2)[1:]
        self.assertIn("PopupManager.OpenAlert", plain)
        self.assertIn("com_alert_action", plain)
        button = finance[:finance.index("### ALERT VFX")]
        self.assertIn("spec_panic_risk_alert", button)
        self.assertIn("spec_bubble_alert", button)
        self.assertIn("spec_finance", button)
        self.assertNotIn("com_alert_action", button)
        self.assertNotIn("PopupManager.OpenAlert", button)

    def test_metadata_uses_game_supported_cmf_dependency_only(self):
        self.assertEqual(self.manifest["load_order"],
                         [json.loads(read(SPEC / ".metadata/metadata.json"))["id"],
                          json.loads(read(CMF / ".metadata/metadata.json"))["id"],
                          "speculative_markets_cmf_compat"])
        metadata = json.loads(read(self.out / ".metadata/metadata.json"))
        relationships = metadata["relationships"]
        cmf_id = "com.github.Victoria-3-Modding-Co-op.Community-Mod-Framework"
        required = [relation for relation in relationships if relation["rel_type"] == "dependency"]
        self.assertEqual([relation["id"] for relation in required], [cmf_id],
                         "stable and beta are alternatives, never simultaneous dependencies")
        self.assertEqual(relationships, required,
                         "the game rejects launcher-only load_after/incompatible_with relationships")
        self.assertEqual(required[0]["version"], "*", "any CMF version, so CMF bugfixes don't mark the patch outdated")
        self.assertTrue(all(relation["resource_type"] == "mod" for relation in relationships))

    def test_finance_buttons_preserve_parent_tab_cycle_after_closing_cmf_and_ledger(self):
        anchor = "GetVariableSystem.Clear('spec_finance_next')"
        parent = [actions for actions in handlers(self.spec) if anchor in actions]
        merged = [actions for actions in handlers(self.merged) if anchor in actions]
        self.assertEqual(len(parent), 4, "icon and label each support a valid or absent journal entry")
        self.assertEqual(len(merged), len(parent))
        for original, patched in zip(parent, merged):
            with self.subTest(original=original[-1]):
                self.assertEqual(original[0], "InformationPanelBar.ClosePanel")
                self.assertEqual(patched, [original[0], "MapListPanelManager.CloseCurrentPanel",
                                           "GetVariableSystem.Clear('com_open_window')", *original[1:]])
                state = run_actions(patched[:3], {"native": True, "ledger": True, "com_open_window": "old"})
                self.assertFalse(state["native"])
                self.assertFalse(state["ledger"])
                self.assertNotIn("com_open_window", state)

    def test_cmf_buttons_yield_finance_before_executing_the_selected_window(self):
        clicks = handlers(type_block(self.merged, "com_sidebar_button"))
        self.assertEqual(len(clicks), 2)
        for index, actions in enumerate(clicks):
            with self.subTest(button=index):
                final = run_actions(actions, {"spec_finance": True, "spec_pick_slot": 2,
                                              "com_open_window": "old_cmf_window"})
                self.assertNotIn("spec_finance", final["at_execute"])
                self.assertNotIn("spec_pick_slot", final["at_execute"])
                self.assertEqual(final["at_execute"]["com_open_window"], "selected_cmf_window")
                self.assertEqual(final["com_open_window"], "selected_cmf_window")

    def test_navigation_watcher_yields_finance_without_closing_cmf(self):
        guard = type_block(self.merged, "spec_cmf_navigation_guard")
        expressions = re.findall(r'trigger_when\s*=\s*"\[([^\n]+)\]"', guard)
        self.assertEqual(len(expressions), 1)
        starts = re.findall(r'on_start\s*=\s*"\[([^\n]+)\]"', guard)
        self.assertNotIn("GetVariableSystem.Clear('com_open_window')", guard)
        self.assertNotRegex(guard, r"\bvisible\s*=")
        self.assertEqual(self.merged.count("spec_cmf_navigation_guard = {}"), 1)
        for finance, cmf, ledger in itertools.product((False, True), repeat=3):
            with self.subTest(finance=finance, cmf=cmf, ledger=ledger):
                state = {"spec_pick_slot": 2, "ledger": ledger}
                if finance:
                    state["spec_finance"] = True
                if cmf:
                    state["com_open_window"] = "selected_cmf_window"
                expression = re.sub(r"GetVariableSystem.Exists\('([^']+)'\)",
                                    lambda m: str(m[1] in state), expressions[0])
                expression = expression.replace("MapListPanelManager.IsVisible", str(ledger))
                active = eval(expression, {"__builtins__": {}},
                              {"And": lambda a, b: a and b, "Or": lambda a, b: a or b})
                self.assertEqual(active, finance and (cmf or ledger))
                final = run_actions(starts, state) if active else state
                if active:
                    self.assertNotIn("spec_finance", final)
                    self.assertNotIn("spec_pick_slot", final)
                else:
                    self.assertEqual(final, state)
                self.assertEqual(final.get("com_open_window"), state.get("com_open_window"))
                self.assertEqual(final["ledger"], ledger)

    def test_build_never_changes_either_parent(self):
        self.assertEqual(hashes(SPEC), self.before["spec"])
        self.assertEqual(hashes(CMF), self.before["cmf"])

    def test_missing_parent_anchors_fail_before_any_output(self):
        mutations = (
            ("spec", "spec_finance_host = {}" if "spec_finance_host = {}" in self.spec else
             "spec_finance_window = {}", "spec_finance_window_removed = {}"),
            ("spec", "GetVariableSystem.Clear('spec_finance_next')", "GetVariableSystem.Clear('removed_finance_next')"),
            ("cmf", "type custom_sidebar =", "type missing_custom_sidebar ="),
            ("cmf", "type com_sidebar_button =", "type missing_com_sidebar_button ="),
            ("cmf", "GetVariableSystem.Set('com_open_window', Scope.GetFlagName)",
             "GetVariableSystem.Set('removed_window', Scope.GetFlagName)"),
        )
        for index, (parent, old, new) in enumerate(mutations):
            with self.subTest(anchor=old):
                base = Path(self.temp.name) / f"invalid-{index}"
                spec, cmf, out = base / "spec", base / "cmf", base / "patch"
                for directory, relative, text in ((spec, SPEC_GUI, self.spec), (cmf, CMF_GUI, self.cmf)):
                    target = directory / relative
                    target.parent.mkdir(parents=True)
                    if directory.name == parent:
                        self.assertIn(old, text, f"Missing parent test anchor {old}")
                        text = text.replace(old, new, 1)
                    target.write_text(text, encoding="utf-8-sig")
                    metadata = directory / ".metadata/metadata.json"
                    metadata.parent.mkdir(parents=True)
                    metadata.write_bytes(((SPEC if directory == spec else CMF) /
                                          ".metadata/metadata.json").read_bytes())
                with self.assertRaises(ValueError):
                    self.builder.build(spec, cmf, out)
                self.assertFalse(out.exists(), "invalid parent created output before validation")
                self.assertFalse((base / "build_manifest.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
