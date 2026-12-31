import json
import re
import shutil
import time
import urllib.request
from pathlib import Path

ROOT = Path(".")
TOPIC_MAP = {
    "Array": "02-Arrays",
    "String": "03-Strings",
    "Binary Search": "04-Binary-Search",
    "Sorting": "05-Sorting",
    "Hash Table": "06-Hashing",
    "Two Pointers": "07-Two-Pointers",
    "Sliding Window": "08-Sliding-Window",
    "Linked List": "09-Linked-List",
    "Stack": "10-Stack",
    "Queue": "11-Queue",
    "Recursion": "12-Recursion",
    "Backtracking": "12-Recursion",
    "Tree": "13-Trees",
    "Binary Tree": "13-Trees",
    "Binary Search Tree": "13-Trees",
    "Graph": "14-Graphs",
    "Dynamic Programming": "15-Dynamic-Programming",
}
PRIORITY = list(TOPIC_MAP)
QUERY = """query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) { topicTags { name } }
}"""

def get_tags(slug):
    payload = json.dumps({"query": QUERY, "variables": {"titleSlug": slug}}).encode()
    request = urllib.request.Request(
        "https://leetcode.com/graphql",
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0",
                 "Referer": "https://leetcode.com/"},
        method="POST",
    )
    last_error = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = json.loads(response.read().decode())
            question = data.get("data", {}).get("question")
            if not question:
                raise RuntimeError("LeetCode returned no question data")
            return [tag["name"] for tag in question.get("topicTags", [])]
        except Exception as exc:
            last_error = exc
            time.sleep(attempt + 1)
    raise RuntimeError(f"Could not fetch topic tags for {slug}: {last_error}")

def main():
    # LeetHub uploads folders such as 0001-two-sum at repository root.
    candidates = sorted(
        path for path in ROOT.iterdir()
        if path.is_dir() and re.match(r"^\d+-[a-z0-9-]+$", path.name)
    )
    for source in candidates:
        slug = re.sub(r"^\d+-", "", source.name)
        tags = get_tags(slug)
        topic_folder = next(
            (TOPIC_MAP[tag] for tag in PRIORITY if tag in tags),
            "99-Other",
        )
        destination = ROOT / topic_folder / source.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            print(f"Destination already exists, leaving source untouched: {destination}")
            continue
        shutil.move(str(source), str(destination))
        print(f"Moved {source.name} -> {destination}; tags={tags}")

if __name__ == "__main__":
    main()
