"""SessionStart hook (after a context summary): put the garment review back in context.

The summary keeps AGENTS.md but drops what a skill loaded, so the review's rules are printed again from
docs/garment-review.md (sections 1-4 and the record; the evidence list is left out).
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
source = root / "docs" / "garment-review.md"
try:
    text = source.read_text(encoding="utf-8")
except OSError:
    sys.exit(0)
rules = text.split("\n## Evidence", 1)[0].rstrip()
context = ("The conversation was summarised. The garment review's rules, from docs/garment-review.md, are repeated "
           "here so they are not lost. If this session works on a garment, read the outfit skill's SKILL.md again "
           "too, and run `python outfit.py audit <item>` before showing a garment or deploying.\n\n" + rules)
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}))
