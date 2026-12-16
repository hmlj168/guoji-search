"""Serper Google Search API wrapper.

Usage:
    python3 serper_search.py "query" [--type search|news|images|scholar] [--num 10] [--gl us] [--hl en]
"""
import argparse
import json
import os
import sys
import urllib.request

SERPER_TOKEN_FILE = os.environ.get(
    "SERPER_TOKEN_FILE",
    os.path.expanduser("~/.config/guoji-search/serper-token.txt"),
)


def serper_search(query: str, search_type: str = "search", num: int = 10, gl: str = "us", hl: str = "en") -> dict:
    """Call Serper API and return parsed results."""
    if not os.path.exists(SERPER_TOKEN_FILE):
        print(f"ERROR: Serper token file not found: {SERPER_TOKEN_FILE}", file=sys.stderr)
        sys.exit(1)

    api_key = open(SERPER_TOKEN_FILE).read().strip()
    url = f"https://google.serper.dev/{search_type}"

    payload = json.dumps({"q": query, "num": num, "gl": gl, "hl": hl}).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"ERROR: Serper API call failed: {e}", file=sys.stderr)
        sys.exit(1)


def format_results(data: dict) -> None:
    """Print search results in readable format."""
    results = []
    for key in ["organic", "results", "news", "images", "videos"]:
        if key in data:
            results = data[key]
            break

    print(f"\n=== Serper {data.get('searchParameters', {}).get('type', 'search')} results ===")
    print(f"Query: {data.get('searchParameters', {}).get('q', 'unknown')}")
    print(f"Total results: {len(results)}\n")

    for i, r in enumerate(results[:10], 1):
        title = r.get("title", "N/A")
        link = r.get("link", r.get("url", "N/A"))
        snippet = r.get("snippet", r.get("description", ""))
        print(f"{i}. {title}")
        print(f"   URL: {link}")
        if snippet:
            print(f"   {snippet[:200]}")
        print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serper Google Search API")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--type", choices=["search", "news", "images", "scholar", "videos", "places"],
                        default="search", help="Search type")
    parser.add_argument("--num", type=int, default=10, help="Number of results")
    parser.add_argument("--gl", default="us", help="Country code")
    parser.add_argument("--hl", default="en", help="Language code")
    args = parser.parse_args()

    data = serper_search(args.query, args.type, args.num, args.gl, args.hl)
    format_results(data)

    # Also output JSON for programmatic use
    print("---JSON_OUTPUT---")
    print(json.dumps(data, indent=2))
