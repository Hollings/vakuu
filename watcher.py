"""Watch Claude Code stream-json output and post thinking blocks to the STS2 event log.

Usage: py watcher.py [path/to/stream.jsonl]

Tails the stream file, extracts thinking blocks from assistant messages,
and POSTs them to http://localhost:9000/log so they appear in the in-game
event log sidebar.

Also posts tool_use (Bash commands) and text blocks for visibility.
"""
import json
import os
import sys
import time
import requests

API = "http://localhost:9000"
DEFAULT_STREAM = os.path.join(os.path.dirname(__file__), "stream.jsonl")


def post_log(message, tag=None):
    """Post a message to the in-game event log."""
    d = {"message": message}
    if tag:
        d["tag"] = tag
    try:
        requests.post(API + "/log", json=d, timeout=2)
    except Exception:
        pass


def process_event(event_json):
    """Parse a stream-json event and post relevant content to the game log."""
    try:
        data = json.loads(event_json)
    except json.JSONDecodeError:
        return

    event = data.get("event", data)
    event_type = event.get("type", "")

    if event_type == "assistant":
        message = event.get("message", {})
        content = message.get("content", [])

        for block in content:
            block_type = block.get("type", "")

            if block_type == "thinking":
                text = block.get("thinking", "").strip()
                if text and len(text) > 10:
                    if len(text) > 1000:
                        text = text[:997] + "..."
                    post_log(text, tag="think")

            elif block_type == "text":
                text = block.get("text", "").strip()
                if text and len(text) > 5:
                    if len(text) > 1000:
                        text = text[:997] + "..."
                    post_log(text, tag="info")


    elif event_type == "result":
        cost = event.get("total_cost_usd", 0)
        if cost:
            post_log("Session cost: $%.4f" % cost, tag="info")


def tail_file(path):
    """Tail a file, yielding new lines as they appear."""
    # Wait for file to exist
    while not os.path.exists(path):
        print("Waiting for %s..." % path)
        time.sleep(1)

    print("Watching %s" % path)
    post_log("Watcher connected", tag="info")

    with open(path, "r", encoding="utf-8") as f:
        # Start from end of file
        f.seek(0, 2)

        while True:
            line = f.readline()
            if line:
                line = line.strip()
                if line:
                    yield line
            else:
                time.sleep(0.2)


def main():
    stream_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_STREAM
    print("STS2 AI Player Watcher")
    print("Stream: %s" % stream_path)
    print("API: %s" % API)
    print()

    for line in tail_file(stream_path):
        process_event(line)


if __name__ == "__main__":
    main()
