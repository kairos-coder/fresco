#!/usr/bin/env python3
"""Upload metadata queue: story JSON -> YouTube/TikTok queue entries.

House settings every video: Public, Not made for kids, altered/AI content
disclosure YES, Entertainment, English. Kewaqu/Wabanaki-inspired stories
carry the tradition label. Nothing here posts; Matthew gates publish.
"""
import json, sys

DOOR = "Play Pugna Olympi free: https://kairos-coder.github.io/gaia/battle-olympus/"
LABEL = ("Original story by Matthew, inspired by living Wabanaki tradition "
         "— not a traditional account.")

def entry(story):
    desc = [story["title"], "Ealdforn — cards, sky, and worlds.", DOOR]
    if story.get("tradition_label"):
        desc.insert(1, LABEL)
    return {
        "id": story["id"], "title": story["title"],
        "description": "\n".join(desc),
        "visibility": "public", "made_for_kids": False,
        "ai_disclosure": True, "category": "Entertainment", "language": "en",
        "tiktok_caption": story["title"] + " #ealdforn #mythology",
    }

if __name__ == "__main__":
    print(json.dumps([entry(json.load(open(p))) for p in sys.argv[1:]], indent=1))
