"""Standalone preview for the Secret Santa GBI Seoul email.

This script never sends anything. It renders the exact HTML that the
app would email, swaps the CID reference for the local image path so a
browser can show the Santa seal, and writes preview files to the repo
root.

Usage:
    python preview_email.py
"""

from pathlib import Path

from secret_santa.email_sender import SANTA_IMAGE
from secret_santa.email_template import (
    build_html_email,
    build_text_email
)


REPO_ROOT = Path(__file__).resolve().parent

CID = "<preview-santa@local>"

ASSET_SRC = SANTA_IMAGE.relative_to(REPO_ROOT).as_posix()


# =================================
# FICTIONAL SAMPLE DATA
# =================================

SAMPLE = {
    "giver": "Grace Kim",
    "receiver": "Daniel Park",
    "wishlist": (
        "1. A warm wool scarf — any shade of green\n"
        "2. A devotional book for the winter season\n"
        "3. Handwritten recipes for a cozy Christmas dinner\n"
        "4. A small potted plant for my desk"
    ),
    "prayer": (
        "Please pray for my mother's recovery after her surgery, and "
        "for peace and patience for our family in this season.\n"
        "\n"
        "Also pray that I would use my time and my words to encourage "
        "the people around me."
    ),
}

LONG = {
    "giver": "Maria Fernanda de los Ángeles O'Brien-Smith",
    "receiver": "Alexandria Catherine Montgomery-Wellington",
    "wishlist": (
        "1. A long wishlist line to test wrapping: "
        "https://example.com/a/very/long/link/that/should/never/"
        "push/the/layout/sideways\n"
        "2. A second entry with a detailed description that keeps "
        "going, so the card has to grow naturally without breaking "
        "the layout on a narrow phone screen.\n"
        "3. Something small and thoughtful, wrapped in paper rather "
        "than plastic, if that is possible."
    ),
    "prayer": (
        "Please pray for my family as we walk through a season of "
        "change. We are grateful for God's faithfulness, even when "
        "the path is not clear yet, and we would love prayer for "
        "wisdom, unity and health.\n"
        "\n"
        "Please also pray for the students in our church community "
        "who are preparing for exams, and for the leaders who serve "
        "them quietly every week. None of them are None or NaN — "
        "they are all real people who matter."
    ),
}

EMPTY = {
    "giver": "Grace Kim",
    "receiver": "Daniel Park",
    "wishlist": "",
    "prayer": "",
}


# =================================
# RENDER
# =================================

def write_preview(file_name, details):
    html = build_html_email(details, CID).replace(
        f"cid:{CID[1:-1]}",
        ASSET_SRC
    )

    output = REPO_ROOT / file_name
    output.write_text(html, encoding="utf-8")

    return output


def main():
    previews = [
        ("email_preview.html", SAMPLE),
        ("email_preview_long.html", LONG),
        ("email_preview_empty.html", EMPTY),
    ]

    for file_name, details in previews:
        print("wrote", write_preview(file_name, details).name)

    text_output = REPO_ROOT / "email_preview.txt"
    text_output.write_text(
        build_text_email(SAMPLE),
        encoding="utf-8"
    )

    print("wrote", text_output.name)
    print("no email was sent")


if __name__ == "__main__":
    main()
