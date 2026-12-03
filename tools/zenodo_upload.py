#!/usr/bin/env python3
"""Deposit a talk on Zenodo as a *draft*, from a ``<TALK-ID>.zenodo.json`` record.

    uv run --with requests python tools/zenodo_upload.py draft <TALK-ID>.zenodo.json
    uv run --with requests python tools/zenodo_upload.py communities <TALK-ID>.zenodo.json RECID

``draft`` creates a new draft with the record's metadata, uploads its files,
reserves a Zenodo DOI for it, and points the draft at the record's ``community`` for review.  Nothing is
published: review the draft on zenodo.org and press "Submit for review" (or
"Publish") there.  A draft can target only one community, so ``communities``
asks the record's further ``communities`` to include it once it is published.

The token comes from ``$ZENODO_TOKEN``, or else from a ``ZENODO_TOKEN=...``
line in a ``.env`` file in the current directory (git-ignored here).  The record file is JSON::

    {
      "metadata": {...},          # InvenioRDM metadata, as for POST /api/records
      "custom_fields": {...},     # optional, e.g. "meeting:meeting"
      "files": ["slides.pdf"],    # paths relative to the record file
      "community": "linkml",      # slug or id; the draft's review target
      "communities": ["con"]      # slugs or ids, requested after publishing
    }
"""

import argparse
import json
import os
import pathlib
import sys

import requests

API = "https://zenodo.org/api"


def token() -> str | None:
    if os.environ.get("ZENODO_TOKEN"):
        return os.environ["ZENODO_TOKEN"]
    env = pathlib.Path(".env")
    if env.is_file():
        for line in env.read_text().splitlines():
            key, sep, value = line.strip().removeprefix("export ").partition("=")
            if sep and key.strip() == "ZENODO_TOKEN":
                return value.strip().strip("'\"")
    return None


def check(r: requests.Response) -> dict:
    if not r.ok:
        sys.exit(f"{r.request.method} {r.url} -> {r.status_code}\n{r.text}")
    return r.json() if r.content else {}


def community_id(s: requests.Session, slug_or_id: str) -> str:
    return check(s.get(f"{API}/communities/{slug_or_id}"))["id"]


def load(path: pathlib.Path) -> dict:
    rec = json.loads(path.read_text())
    missing = [f for f in rec.get("files", []) if not (path.parent / f).is_file()]
    if missing:
        sys.exit(f"missing files next to {path}: {missing}")
    return rec


def draft(s: requests.Session, path: pathlib.Path, rec: dict) -> None:
    files = rec.get("files", [])
    d = check(s.post(f"{API}/records", json={
        "metadata": rec["metadata"],
        "custom_fields": rec.get("custom_fields", {}),
        "files": {"enabled": bool(files)},
    }))
    rid = d["id"]
    if files:
        check(s.post(f"{API}/records/{rid}/draft/files",
                     json=[{"key": pathlib.Path(f).name} for f in files]))
        for f in files:
            key = pathlib.Path(f).name
            with open(path.parent / f, "rb") as fh:
                check(s.put(f"{API}/records/{rid}/draft/files/{key}/content", data=fh,
                            headers={"Content-Type": "application/octet-stream"}))
            check(s.post(f"{API}/records/{rid}/draft/files/{key}/commit"))
            print(f"uploaded {key}")
    doi = check(s.post(f"{API}/records/{rid}/draft/pids/doi"))["pids"]["doi"]["identifier"]
    print(f"reserved DOI: {doi}")
    if rec.get("community"):
        check(s.put(f"{API}/records/{rid}/draft/review", json={
            "receiver": {"community": community_id(s, rec["community"])},
            "type": "community-submission",
        }))
        print(f"review target: {rec['community']}")
    print(f"draft: https://zenodo.org/uploads/{rid}  (not published; review it there)")


def communities(s: requests.Session, rec: dict, rid: str) -> None:
    ids = [{"id": community_id(s, c)} for c in rec.get("communities", [])]
    if not ids:
        sys.exit("no further communities in the record")
    print(json.dumps(check(s.post(f"{API}/records/{rid}/communities",
                                  json={"communities": ids})), indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["draft", "communities"])
    ap.add_argument("record", type=pathlib.Path, help="the <TALK-ID>.zenodo.json file")
    ap.add_argument("recid", nargs="?", help="the published record id (for 'communities')")
    args = ap.parse_args()
    rec = load(args.record)
    key = token()
    if not key:
        sys.exit("set ZENODO_TOKEN, in the environment or in ./.env")
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {key}"
    if args.action == "draft":
        draft(s, args.record, rec)
    else:
        if not args.recid:
            sys.exit("'communities' needs the published record id")
        communities(s, rec, args.recid)


if __name__ == "__main__":
    main()
