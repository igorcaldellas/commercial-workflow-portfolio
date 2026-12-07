"""Reproducible synthetic commercial analytics. Standard library only; no network."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / "examples/reporting/scenario.json"
STAGES = ["Appointment scheduled", "Qualified to buy", "Presentation scheduled", "Decision maker bought-in", "Contract sent", "Closed won", "Closed lost"]

def load_source(path=SOURCE):
    s = json.loads(Path(path).read_text(encoding="utf-8"))
    if s.get("synthetic") is not True:
        raise ValueError("Only explicitly synthetic sources are accepted")
    for c in s["contacts"]:
        if not c["Email"].endswith(".example.com"):
            raise ValueError("Only reserved example.com addresses are accepted")
    for key in ["companies", "deals"]:
        ids = [x["id"] for x in s[key]]
        if len(set(ids)) != len(ids):
            raise ValueError(f"Duplicate {key} ID")
    if len({c["Email"] for c in s["contacts"]}) != len(s["contacts"]):
        raise ValueError("Duplicate contact email")
    return s

def clean_events(raw, contact_ids):
    seen, rows, rejected = {}, [], []
    for e in raw:
        if e["id"] in seen:
            if seen[e["id"]] != e:
                raise ValueError("Conflicting duplicate event")
            rejected.append({"id": e["id"], "reason": "duplicate_event"})
            continue
        seen[e["id"]] = e
        if e["contact_id"] not in contact_ids:
            rejected.append({"id": e["id"], "reason": "orphan_contact"})
            continue
        date.fromisoformat(e["date"])
        rows.append(e)
    return rows, rejected

def transform(s):
    companies = [{"company_id": c["id"], "company": c["name"], "segment": c["segment"]} for c in s["companies"]]
    domain_ids = {c["domain"]: c["id"] for c in s["companies"]}
    contacts = [{"contact_id": f"CT-{i+1}", "company_id": domain_ids[c["Company domain name"]], "name": c["First name"], "email": c["Email"], "lifecycle": c["Lifecycle stage"]} for i, c in enumerate(s["contacts"])]
    cids = {c["contact_id"] for c in contacts}
    coids = {c["company_id"] for c in companies}
    stage_ids = {x.lower(): i+1 for i, x in enumerate(STAGES)}
    deals = []
    for d in s["deals"]:
        if d["companyId"] not in coids or d["contactId"] not in cids:
            raise ValueError("Broken deal foreign key")
        if d["amount"] is not None and d["amount"] < 0:
            raise ValueError("Negative amount")
        stage_id = stage_ids[d["hubspotStage"].lower()]
        deals.append({"deal_id": d["id"], "company_id": d["companyId"], "contact_id": d["contactId"], "stage_id": stage_id, "amount": d["amount"], "owner": d.get("owner", ""), "opened": d.get("opened"), "closed": d.get("closed"), "outcome": "won" if stage_id == 6 else "lost" if stage_id == 7 else "open"})
    raw, meetings = [], []
    start = date(2026, 11, 1)
    for i, c in enumerate(contacts):
        channel = ["Email", "LinkedIn", "WhatsApp"][i % 3]
        at = start + timedelta(days=i % 22)
        raw.append({"id": f"ACT-{i+1}", "contact_id": c["contact_id"], "channel": channel, "type": "outreach", "date": at.isoformat()})
        if (i * 7) % 12 < 4:
            raw.append({"id": f"REPLY-{i+1}", "contact_id": c["contact_id"], "channel": channel, "type": "reply", "date": (at+timedelta(days=1)).isoformat()})
        if i < 24:
            held = i < 18
            meetings.append({"meeting_id": f"MTG-{i+1}", "contact_id": c["contact_id"], "booked_date": (at+timedelta(days=2)).isoformat(), "held_date": (at+timedelta(days=4)).isoformat() if held else None, "state": "held" if held else "scheduled"})
    raw.extend([dict(raw[0]), {"id": "ORPHAN-DEMO", "contact_id": "CT-UNKNOWN", "channel": "Email", "type": "outreach", "date": "2026-11-02"}])
    events, rejected = clean_events(raw, cids)
    by = lambda key: Counter(e["contact_id"] for e in events if e["type"] == key)
    reached, replies = len(by("outreach")), len(by("reply"))
    won = [d for d in deals if d["outcome"] == "won"]
    closed = [d for d in deals if d["outcome"] != "open"]
    metrics = {"synthetic": True, "as_of": s["asOf"], "companies": len(companies), "contacts": len(contacts), "deals": len(deals), "open_deals": sum(d["outcome"] == "open" for d in deals), "won": len(won), "lost": len(closed)-len(won), "win_rate": len(won)/len(closed) if closed else None, "contracted_value": sum(d["amount"] or 0 for d in won), "reached": reached, "replies": replies, "reply_rate": replies/reached if reached else None, "meetings_booked": len(meetings), "meetings_held": sum(m["state"] == "held" for m in meetings), "unknown_amounts": sum(d["amount"] is None for d in deals), "missing_owners": sum(not d["owner"] for d in deals), "rejected_events": len(rejected), "external_requests": 0, "llm_calls": 0, "messages_sent": 0}
    dates = [{"date": (start+timedelta(days=i)).isoformat(), "month": (start+timedelta(days=i)).strftime("%Y-%m")} for i in range(96)]
    return {"Companies": companies, "Contacts": contacts, "Deals": deals, "Events": events, "Meetings": meetings, "Dates": dates, "Stages": [{"stage_id": i+1, "stage": x, "sort": i+1} for i, x in enumerate(STAGES)]}, metrics, rejected

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def run(output=None):
    output = Path(output) if output else ROOT / "output"
    tables, metrics, rejected = transform(load_source())
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        write_csv(output / f"{name}.csv", rows)
    (output / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (output / "quality.json").write_text(json.dumps({"synthetic": True, "rejected": rejected, "reason_counts": dict(Counter(x["reason"] for x in rejected))}, indent=2)+"\n", encoding="utf-8")
    # SQLite stays local and is excluded from Git; CSVs/JSON are the public outputs.
    db = sqlite3.connect(output / "analytics.sqlite")
    try:
        for name, rows in tables.items():
            db.execute(f'DROP TABLE IF EXISTS "{name}"')
            cols = list(rows[0])
            types = {c: "REAL" if c == "amount" else "INTEGER" if c in {"stage_id", "sort"} else "TEXT" for c in cols}
            db.execute(f'CREATE TABLE "{name}" (' + ",".join(f'"{c}" {types[c]}' for c in cols) + ")")
            db.executemany(f'INSERT INTO "{name}" VALUES ('+",".join("?" for _ in cols)+")", [tuple(r[c] for c in cols) for r in rows])
        db.commit()
    finally:
        db.close()
    paths = sorted(p for p in output.iterdir() if p.suffix in {".csv", ".json"} and p.name != "manifest.json")
    manifest = {"synthetic": True, "dataset": "synthetic-v1", "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return metrics

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.output), ensure_ascii=False))
