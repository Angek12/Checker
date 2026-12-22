import html
import json
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from checker.detection.engine import MEDIUM_FROM, analyse
from checker.detection.model import fit_model, load_messages, load_training_messages


def summarise(rows, flagged):
    scams = [f for r, f in zip(rows, flagged, strict=True) if r["label"] == "scam"]
    safe = [f for r, f in zip(rows, flagged, strict=True) if r["label"] == "safe"]
    return {
        "scams": len(scams),
        "scams_caught": sum(scams),
        "safe": len(safe),
        "safe_wrongly_flagged": sum(safe),
    }


class Command(BaseCommand):
    help = "Measure the checker on messages that were not used for training."

    def add_arguments(self, parser):
        parser.add_argument("--momo-xml", type=Path, help="An SMS backup of real payment notices (not included).")

    def handle(self, *args, **options):
        rwanda, english = load_training_messages()
        # Real messages you collect are used for testing here, never for training.
        collected = [r for r in rwanda if r["source"] == "collected"]
        model = fit_model([r for r in rwanda if r["source"] != "collected"], english)

        sets = {name: load_messages(path) for name, path in settings.TEST_PATHS.items()}
        if collected:
            sets["collected"] = collected
        report = {name: self.measure(rows, model) for name, rows in sets.items()}
        if options["momo_xml"]:
            report["real_momo_notices"] = self.payment_notices(options["momo_xml"], model)
        settings.REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        self.stdout.write(json.dumps(report, indent=2))

    def measure(self, rows, model):
        flagged = [analyse(r["text"], model)["score"] >= MEDIUM_FROM for r in rows]
        result = summarise(rows, flagged)
        for language in sorted({r["language"] for r in rows}):
            pairs = [(r, f) for r, f in zip(rows, flagged, strict=True) if r["language"] == language]
            result[language] = summarise([r for r, _ in pairs], [f for _, f in pairs])
        result["wrong_ids"] = [r["id"] for r, f in zip(rows, flagged, strict=True) if f != (r["label"] == "scam")]
        return result

    def payment_notices(self, path, model):
        bodies = re.findall(r'\bbody="([^"]*)"', path.read_text(encoding="utf-8"))
        levels = [analyse(html.unescape(b)[:1000], model)["level"] for b in bodies]
        return {"notices": len(levels), **{level: levels.count(level) for level in ("low", "medium", "high")}}
