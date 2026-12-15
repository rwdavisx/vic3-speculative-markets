"""Negative controls for verify.py. Mutate disposable copies, never the mod."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import shutil
import verify


def check_mutations(mod):
    inputs = (
        "events/spec_markets_story_events.txt", "events/spec_bluechip_events.txt",
        "localization/english/spec_markets_l_english.yml", "common/on_actions/spec_story_on_actions.txt",
        "common/script_values/00_spec_config.txt",
    )
    experiments = [
        ("change only one bank weight", inputs[0], "50 = {\n\t\tcustom_tooltip = {\n\t\t\ttext = spec_story_conf_down_8", "55 = {\n\t\tcustom_tooltip = {\n\t\t\ttext = spec_story_conf_down_8"),
        ("reverse the verdict recipients", inputs[0], "id = spec_story.10 days = 150", "id = spec_story.11 days = 150"),
        ("delay an inquiry by a month", inputs[0], "id = spec_story.9 days = 180", "id = spec_story.9 days = 210"),
        ("shift bank-run radicals to poorer workers", inputs[0], 'spec_story_conf = { AMOUNT = -8 }\n\t\t}\n\t\tadd_radicals = { value = small_radicals strata = middle }\n\t\t\t}', 'spec_story_conf = { AMOUNT = -8 }\n\t\t}\n\t\tadd_radicals = { value = small_radicals strata = lower }\n\t\t\t}'),
        ("allow a follow-up to roll as an initial story", inputs[3], "100 = spec_story.23", "100 = spec_story.23\n\t\t100 = spec_story.24"),
        ("restore biennial story availability", inputs[4], "spec_cfg_stories_story_gap = 365", "spec_cfg_stories_story_gap = 730"),
    ]
    with TemporaryDirectory() as tmp:
        copy = Path(tmp)
        for filename in inputs:
            target = copy / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(mod / filename, target)
        with redirect_stdout(StringIO()):
            verify.audit(copy)
        for name, filename, old, new in experiments:
            target = copy / filename
            text = target.read_text(encoding="utf-8-sig")
            start = end = 0
            if name in {"change only one bank weight", "shift bank-run radicals to poorer workers"}:
                start = text.index("name = spec_story.3.b")
                end = text.index("\n\toption = {", start)
            else:
                end = len(text)
            section = text[start:end]
            if section.count(old) != 1:
                raise ValueError(f"Ambiguous mutation: {name}")
            target.write_text(text[:start] + section.replace(old, new) + text[end:], encoding="utf-8-sig")
            try:
                with redirect_stdout(StringIO()):
                    verify.audit(copy)
            except ValueError:
                print(f"PASS detected: {name}")
            else:
                raise RuntimeError(f"Missed mutation: {name}")
            shutil.copyfile(mod / filename, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path)
    check_mutations(parser.parse_args().mod)
