"""Helper script to send an approved scheduled post payload to a local personal app."""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "resources" / "app_config.json"


def load_config(config_path: Path) -> dict:
    """Load local personal app configuration without storing credentials."""
    if not config_path.exists():
        raise FileNotFoundError(
            f"Config not found at {config_path}. Copy app_config.example.json to app_config.json and set your local app URL."
        )
    with config_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def build_payload(args: argparse.Namespace) -> dict:
    """Validate inputs and construct the JSON payload for the local app."""
    media_path = Path(args.media).resolve()
    if not media_path.exists():
        raise FileNotFoundError(f"Media file not found: {media_path}")

    thumbnail_path = None
    if args.thumbnail:
        thumb = Path(args.thumbnail).resolve()
        if not thumb.exists():
            raise FileNotFoundError(f"Thumbnail file not found: {thumb}")
        thumbnail_path = str(thumb)

    if args.caption_file:
        caption_path = Path(args.caption_file).resolve()
        if not caption_path.exists():
            raise FileNotFoundError(f"Caption file not found: {caption_path}")
        caption = caption_path.read_text(encoding="utf-8").strip()
    elif args.caption:
        caption = args.caption.strip()
    else:
        raise ValueError("Provide either --caption or --caption-file.")

    return {
        "media_path": str(media_path),
        "thumbnail_path": thumbnail_path,
        "caption": caption,
        "platforms": args.platforms,
        "scheduled_at": args.schedule_at,
    }


def send_to_local_app(config: dict, payload: dict) -> dict:
    """POST the approved schedule payload to the user's local personal app."""
    base_url = config["base_url"].rstrip("/")
    endpoint = "/" + config["schedule_endpoint"].lstrip("/")
    url = f"{base_url}{endpoint}"
    timeout = int(config.get("timeout_seconds", 30))

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return {"status": resp.status, "body": body}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Local app returned HTTP {exc.code}: {err_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach local app at {url}: {exc.reason}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Schedule an approved social post via your local personal app."
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to app_config.json")
    parser.add_argument("--media", required=True, help="Path to video or image file")
    parser.add_argument("--thumbnail", help="Optional path to thumbnail image")
    parser.add_argument("--caption", help="Post caption text")
    parser.add_argument("--caption-file", help="Path to text file containing the caption")
    parser.add_argument("--platforms", nargs="+", required=True, help="Target platforms (e.g. instagram facebook)")
    parser.add_argument("--schedule-at", required=True, help="ISO-8601 timestamp (e.g. 2026-12-30T18:00:00+05:00)")
    parser.add_argument("--dry-run", action="store_true", help="Print payload without sending to local app")
    parser.add_argument("--execute", action="store_true", help="Send the payload to the local app")
    args = parser.parse_args()

    payload = build_payload(args)

    if args.dry_run or not args.execute:
        print("DRY RUN — payload ready (pass --execute to send to local app):")
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    config = load_config(args.config)
    result = send_to_local_app(config, payload)
    print(f"Scheduled via {config['base_url']}: HTTP {result['status']}")
    if result["body"]:
        print(result["body"])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
