import base64
from pathlib import Path

from email.message import EmailMessage
from email.utils import make_msgid

from googleapiclient.discovery import build

from secret_santa.email_template import (
    SUBJECT,
    build_html_email,
    build_text_email
)


ASSETS_DIR = (
    Path(__file__).resolve().parent.parent
    / "assets"
)

SANTA_IMAGE = ASSETS_DIR / "santa.png"


def email_sender(
    matches,
    credentials,
    progress_callback=None
):

    if not SANTA_IMAGE.exists():
        raise FileNotFoundError(
            f"Santa image tidak ditemukan:\n{SANTA_IMAGE}"
        )

    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )

    # Dibaca sekali, dipakai untuk semua email
    santa_image_data = SANTA_IMAGE.read_bytes()

    total = len(matches)

    for current, (
        giver_email,
        details
    ) in enumerate(
        matches.items(),
        start=1
    ):

        msg = EmailMessage()

        msg["Subject"] = SUBJECT
        msg["To"] = giver_email

        santa_cid = make_msgid()

        # Plain text fallback + HTML alternative
        msg.set_content(
            build_text_email(details)
        )

        msg.add_alternative(
            build_html_email(details, santa_cid),
            subtype="html"
        )

        # Santa seal stays embedded inline through CID
        msg.get_payload()[-1].add_related(
            santa_image_data,
            maintype="image",
            subtype="png",
            cid=santa_cid
        )

        encoded_message = base64.urlsafe_b64encode(
            msg.as_bytes()
        ).decode()

        service.users().messages().send(
            userId="me",
            body={
                "raw": encoded_message
            }
        ).execute()

        if progress_callback:
            progress_callback(
                current,
                total,
                giver_email
            )
