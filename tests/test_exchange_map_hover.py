"""Exchange map hover contracts for the two zoom levels and the error-log gate."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import centres
import exchanges
import hotfix_report


def marker_widgets(fragment):
    """Read each clickable button and exchange label, with its inherited data contexts."""
    stack = []
    found = []
    tokens = re.compile(r'(\w+)\s*=\s*(?:(\{)|"([^"]*)")|([{}])')
    for hit in tokens.finditer(fragment):
        key, opening, value, brace = hit.groups()
        if opening or brace == "{":
            stack.append((key, {}))
        elif brace == "}":
            kind, fields = stack.pop()
            if ((kind == "button" and "onclick" in fields)
                    or (kind == "textbox" and fields.get("text") == "SPEC_EXCH_NAME")):
                contexts = [props.get("datacontext", "") for _, props in stack]
                found.append((kind, fields.get("tooltip", ""), contexts + [fields.get("datacontext", "")]))
        elif stack:
            stack[-1][1][key] = value
    return found


class ExchangeMapHover(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Minimal vanilla hosts with the visibility guards map_markers patches.
        hosts = []
        for marker, guards in (("city_marker", 2), ("country_diplomacy_marker", 1)):
            hosts.append('widget = {\n\tname = "' + marker + '"\n'
                         + '\twidget = {\n\t\tvisible = "[yes]"\n\t}\n' * guards + '}\n')
        cls.gui = exchanges.map_markers("".join(hosts))
        cls.loc = dict(re.findall(r'^\s*(\w+):\s*"(.*)"$', exchanges.loc() + centres.loc(), re.M))

    def check_marker(self, marker, fragment):
        widgets = marker_widgets(fragment)
        self.assertCountEqual([kind for kind, _, _ in widgets], ["button", "button", "textbox"])
        for kind, key, contexts in widgets:
            with self.subTest(marker=marker, widget=kind, tooltip=key):
                self.assertTrue(any(context.endswith(".GetCountry]") for context in contexts), contexts)
                body = self.loc[key]
                # Keep the displayed exchange's identity distinct from its seat.
                self.assertIn("$SPEC_EXCH_NAME$", body)
                remaining = body.replace("$SPEC_EXCH_NAME$", "")
                for _ in range(10):
                    expanded = re.sub(r'\$(\w+)\$', lambda m: self.loc.get(m[1], m[0]), remaining)
                    if expanded == remaining:
                        break
                    remaining = expanded
                self.assertNotIn("GetPlayer", remaining)
                if not any(re.search(r'\.GetState\]$', context) for context in contexts):
                    self.assertNotRegex(remaining, r'(?<![\w.])State\.')
                self.assertRegex(remaining, r'spec_exch_seat|\bState\.Get(?:CityHubName|Name)')

    def test_country_and_city_hover(self):
        city, country = self.gui.split('widget = {\n\tname = "country_diplomacy_marker"')
        with self.subTest(marker="city"):
            self.check_marker("city", city)
        with self.subTest(marker="country"):
            self.check_marker("country", 'widget = {\n\tname = "country_diplomacy_marker"' + country)

    def test_localization_error_attribution(self):
        template = "[14:18:21][pdx_gui_localize.cpp:140]: PdxDataFetchLocalizedData failed for '{}'"
        self.assertEqual(hotfix_report.classify(template.format("COUNTRY_MAP_TT")), "engine_or_basegame_other")
        self.assertEqual(hotfix_report.classify(template.format("SPEC_MAP_EXCH_TT")), "mod_other_diagnostics")
