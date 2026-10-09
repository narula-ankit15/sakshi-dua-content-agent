"""Save a hand-built email HTML file to the content library as a draft.

Usage:
    python scripts/save_email_draft.py \
        --api https://sakshi-dua-content-agent.fly.dev \
        --topic-id <topic_id> \
        --html email_templates/posh-when-just-a-joke-crosses-the-line.html \
        --template-name "POSH - When Just a Joke Crosses the Line" \
        --subject "When \"just a joke\" crosses the line - a POSH workshop"

Run without --topic-id to list the topics the API knows about. Stdlib only, so
it runs anywhere Python does without installing the app's requirements.
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path


def _call(api: str, method: str, path: str, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"{api.rstrip('/')}{path}", data=data, method=method, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--api", default="http://127.0.0.1:8123")
    parser.add_argument("--topic-id")
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--template-name", required=True)
    parser.add_argument("--subject", action="append", required=True, help="repeat for A/B variants")
    parser.add_argument("--content-tag", default="promotional_communication", choices=["promotional_communication", "service"])
    args = parser.parse_args()

    if not args.topic_id:
        for topic in _call(args.api, "GET", "/topics"):
            print(f"{topic['topic_id']}\t{topic['topic_name']}")
        print("\nRe-run with --topic-id set to one of the ids above.", file=sys.stderr)
        return 1

    result = _call(
        args.api,
        "POST",
        "/content-library/email",
        {
            "topic_id": args.topic_id,
            "campaign_id": f"camp-{int(time.time() * 1000)}-manual",
            "draft": {"subject_lines": args.subject, "html_body": args.html.read_text(encoding="utf-8")},
            "template_name": args.template_name,
            "content_tag": args.content_tag,
            "as_draft": True,
        },
    )
    entry = _call(args.api, "GET", f"/content-library/{result['creative_id']}")
    print(f"Saved draft {entry['template_id']} ({entry['creative_id']}) - status: {entry['status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
