import json
import re
import requests
from pathlib import Path

LISTS = [
	("https://easylist.to/easylist/easylist.txt", "EasyList"),
	("https://easylist.to/easylist/easyprivacy.txt", "EasyPrivacy"),
	("https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_2_Base/filter.txt", "AdGuardBase"),
]

OUT_DIR = Path(__file__).resolve().parents[1] / "extension" / "rules"


def parse_to_dnr(lines):
	rules = []
	rule_id = 1
	for line in lines:
		line = line.strip()
		if not line or line.startswith(("!", ";", "/")):
			continue
		# Very naive conversion: ||domain^ -> urlFilter "||domain^"
		if line.startswith("||") or line.startswith("|http") or line.startswith("*"):
			rules.append({
				"id": rule_id,
				"priority": 1,
				"action": {"type": "block"},
				"condition": {"urlFilter": line}
			})
			rule_id += 1
	return rules


def fetch_lists():
	merged = []
	for url, _name in LISTS:
		resp = requests.get(url, timeout=30)
		resp.raise_for_status()
		merged.extend(resp.text.splitlines())
	return merged


def main():
	OUT_DIR.mkdir(parents=True, exist_ok=True)
	lines = fetch_lists()
	rules = parse_to_dnr(lines)
	# Base: top 5000 rules, Strict: top 10000, Paranoid: all (capped)
	with open(OUT_DIR / "dnr_base.json", "w", encoding="utf-8") as f:
		json.dump(rules[:5000], f)
	with open(OUT_DIR / "dnr_strict.json", "w", encoding="utf-8") as f:
		json.dump(rules[:10000], f)
	with open(OUT_DIR / "dnr_paranoid.json", "w", encoding="utf-8") as f:
		json.dump(rules[:20000], f)
	print("Wrote rulesets to", OUT_DIR)


if __name__ == "__main__":
	main()

