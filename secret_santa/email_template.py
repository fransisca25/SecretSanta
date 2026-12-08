"""Presentation layer for the Secret Santa GBI Seoul email.

This module only builds text. It never talks to Gmail, never reads the
CSV and never holds participant data: every value arrives from the
``matches`` dictionary, is cleaned, escaped and dropped into an
email-safe, table-based layout.

Kept separate from ``email_sender`` so the design can evolve without
touching the delivery code.
"""

import html


# =================================
# BRAND & COPY
# =================================

SUBJECT = "🎄 Secret Santa GBI Seoul — Your Match Is Revealed"

PREVIEW_TEXT = (
    "Your Secret Santa match is revealed — open to see who you "
    "will be blessing this Christmas."
)

HERO_COPY = (
    "The season of giving has begun — and this year the joy of "
    "blessing someone in our church family belongs to you."
)

REVEAL_COPY = (
    "Keep it a secret — and make their Christmas unforgettable."
)

PRAYER_SUBTITLE = "Please hold them in prayer this Christmas."

CLOSING_TITLE = "Merry Christmas"

CLOSING_COPY = (
    "May your home be filled with peace, your table with loved ones, "
    "and your heart with the hope of Christ. Thank you for being part "
    "of our family."
)

CLOSING_SIGNATURE = "With love and prayers,<br />GBI Seoul Family"

QUOTE = (
    "The beauty of Christmas lies not in a world without darkness, "
    "but in the birth of a Light that darkness can never overcome."
)

QUOTE_SOURCE = "John 1:5"

WISHLIST_FALLBACK = (
    "No wishlist was shared this year — a thoughtful surprise, "
    "chosen with care, will mean the world."
)

PRAYER_FALLBACK = (
    "No prayer request was shared this year. You can still keep "
    "them in your prayers this Christmas."
)

RULE = "-" * 44


# =================================
# RESPONSIVE STYLES
# =================================

HEAD_STYLE = """
        body, table, td, a {
            -webkit-text-size-adjust: 100%;
            -ms-text-size-adjust: 100%;
        }
        table, td {
            mso-table-lspace: 0pt;
            mso-table-rspace: 0pt;
        }
        img {
            -ms-interpolation-mode: bicubic;
            border: 0;
            outline: none;
            text-decoration: none;
        }
        a {
            text-decoration: none;
        }

        @media only screen and (max-width: 620px) {
            .wrap {
                padding: 14px 8px 24px 8px !important;
            }
            .hero-pad {
                padding: 26px 20px 30px 20px !important;
            }
            .body-pad {
                padding: 26px 16px !important;
            }
            .closing-pad {
                padding: 28px 20px 26px 20px !important;
            }
            .card-pad {
                padding-left: 16px !important;
                padding-right: 16px !important;
            }
            .hero-title {
                font-size: 32px !important;
            }
            .greeting {
                font-size: 23px !important;
            }
            .hero-copy {
                font-size: 12.5px !important;
            }
            .reveal-name {
                font-size: 29px !important;
            }
            .reveal-pad {
                padding: 22px 12px 20px 12px !important;
            }
            .quote {
                font-size: 16.5px !important;
            }
            .seal {
                width: 92px !important;
                height: 92px !important;
            }
            .eyebrow {
                letter-spacing: 3.4px !important;
            }
        }
"""


# =================================
# TEXT HELPERS
# =================================

def _clean_text(value):
    """Normalize a raw CSV value into plain text.

    Missing cells arrive as ``None`` or ``NaN`` depending on pandas, so
    both are treated as empty instead of being printed to the reader.
    """

    if value is None:
        return ""

    text = (
        str(value)
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .strip()
    )

    if text.lower() in ("nan", "none", "nat"):
        return ""

    return text


def _html_text(value, fallback=""):
    """Escape user data and keep its line breaks safe for HTML."""

    text = _clean_text(value) or fallback

    return html.escape(
        text,
        quote=True
    ).replace("\n", "<br />")


def _capitalize_first(text):
    """Capitalize the opening letter only - wording stays untouched."""

    if text and "a" <= text[0] <= "z":
        return text[0].upper() + text[1:]

    return text


def _display_name(value, fallback):
    return _clean_text(value) or fallback


# =================================
# PLAIN TEXT FALLBACK
# =================================

def build_text_email(details):

    giver = _display_name(details.get("giver"), "friend")

    receiver = _display_name(
        details.get("receiver"),
        "your Secret Santa match"
    )

    wishlist = (
        _clean_text(details.get("wishlist"))
        or WISHLIST_FALLBACK
    )

    prayer = (
        _capitalize_first(_clean_text(details.get("prayer")))
        or PRAYER_FALLBACK
    )

    return f"""Dear {giver},

SECRET SANTA · GBI SEOUL
Christmas 2025

{HERO_COPY}

{RULE}
YOU ARE SECRET SANTA FOR
{receiver}
{RULE}

{REVEAL_COPY}

{RULE}
WISHLIST
{RULE}
{wishlist}

{RULE}
PRAYER REQUEST
{RULE}
{PRAYER_SUBTITLE}

{prayer}

{RULE}
"{QUOTE}"
— {QUOTE_SOURCE}

{CLOSING_TITLE.upper()}
{CLOSING_COPY}

With love and prayers,
The GBI Seoul Family

{RULE}
SECRET SANTA · GBI SEOUL
Please keep your match a secret — that is half the joy.
"""


# =================================
# HTML EMAIL
# =================================

def build_html_email(details, santa_cid):

    giver = _display_name(details.get("giver"), "friend")

    receiver = _display_name(
        details.get("receiver"),
        "your Secret Santa match"
    )

    giver_html = html.escape(giver, quote=True)
    receiver_html = html.escape(receiver, quote=True)

    wishlist_html = _html_text(
        details.get("wishlist"),
        WISHLIST_FALLBACK
    )

    prayer_html = _html_text(
        _capitalize_first(_clean_text(details.get("prayer"))),
        PRAYER_FALLBACK
    )

    santa_src = f"cid:{santa_cid[1:-1]}"

    return f"""<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" lang="en">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="x-apple-disable-message-reformatting" />
    <meta name="format-detection" content="telephone=no,address=no,email=no,date=no" />
    <meta name="color-scheme" content="light" />
    <meta name="supported-color-schemes" content="light" />
    <title>Secret Santa GBI Seoul</title>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&amp;family=Jost:wght@300;400;500&amp;display=swap" rel="stylesheet" />
    <style type="text/css">{HEAD_STYLE}</style>
</head>

<body style="margin:0; padding:0; width:100%; background-color:#EFE4D2;">

    <!-- Inbox preview line -->
    <div style="display:none; font-size:1px; color:#EFE4D2; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">
        {PREVIEW_TEXT}&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;&nbsp;&zwnj;
    </div>

    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#EFE4D2;">
        <tr>
            <td class="wrap" align="center" style="padding:30px 12px 38px 12px;">

                <!--[if mso]>
                <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" align="center">
                    <tr>
                        <td width="600">
                <![endif]-->

                <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%; max-width:600px; background-color:#FBF7EC; border:1px solid #E0D2B2; border-radius:3px; overflow:hidden;">

                    <!-- Gold edge -->
                    <tr>
                        <td style="height:4px; font-size:1px; line-height:1px; background-color:#C6A15B; background-image:linear-gradient(90deg,#8E6B2F,#E9D6A9,#C6A15B,#E9D6A9,#8E6B2F);">&nbsp;</td>
                    </tr>

                    <!-- ================= HERO ================= -->
                    <tr>
                        <td class="hero-pad" align="center" style="padding:34px 36px 36px 36px; background-color:#0F3A2B; background-image:linear-gradient(158deg,#15493A 0%,#0F3A2B 52%,#0A271F 100%);">

                            <div style="font-family:Georgia,'Times New Roman',serif; font-size:12px; line-height:1; letter-spacing:12px; color:#336653;">&#10053;&nbsp;&#10022;&nbsp;&#10053;</div>

                            <!-- Santa seal (embedded via CID) -->
                            <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:20px auto 0 auto; background-color:#0A271F; border:1px solid #9C7B36;">
                                <tr>
                                    <td style="padding:3px; background-color:#0A271F;">
                                        <img src="{santa_src}" alt="Secret Santa GBI Seoul" width="104" height="104" class="seal" style="display:block; width:104px; height:104px; border:1px solid #C6A15B;" />
                                    </td>
                                </tr>
                            </table>

                            <div class="eyebrow" style="padding-top:22px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:9px; line-height:1.8; letter-spacing:4.6px; text-transform:uppercase; color:#D9BE86;">
                                GBI Seoul
                            </div>

                            <div class="hero-title" style="padding-top:8px; font-family:'Cormorant Garamond','Playfair Display',Georgia,'Times New Roman',serif; font-size:40px; line-height:1.15; letter-spacing:0.6px; color:#FBF6E9;">
                                Secret Santa
                            </div>

                            <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:18px auto 0 auto;">
                                <tr>
                                    <td style="width:46px; height:1px; font-size:1px; line-height:1px; background-color:#3A6A56;">&nbsp;</td>
                                    <td style="padding:0 11px; font-size:10px; line-height:1px; color:#C6A15B;">&#10022;</td>
                                    <td style="width:46px; height:1px; font-size:1px; line-height:1px; background-color:#3A6A56;">&nbsp;</td>
                                </tr>
                            </table>

                            <div class="greeting" style="padding-top:22px; font-family:'Cormorant Garamond','Playfair Display',Georgia,serif; font-size:27px; line-height:1.35; font-style:italic; color:#F6EEDC;">
                                Merry Christmas, {giver_html}
                            </div>

                            <div class="hero-copy" style="padding-top:12px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:13.5px; line-height:1.9; color:#CBD9CF;">
                                {HERO_COPY}
                            </div>

                        </td>
                    </tr>

                    <!-- Gold seam -->
                    <tr>
                        <td style="height:1px; font-size:1px; line-height:1px; background-color:#C6A15B;">&nbsp;</td>
                    </tr>

                    <!-- ================= BODY ================= -->
                    <tr>
                        <td class="body-pad" style="padding:32px 30px 30px 30px; background-color:#FBF7EC;">

                            <!-- ---------- SECRET SANTA REVEAL ---------- -->
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#5A1224; background-image:linear-gradient(158deg,#6B1A2F 0%,#5A1224 55%,#3F0C18 100%); border:1px solid #C6A15B; box-shadow:0 8px 18px rgba(58,10,24,0.14);">
                                <tr>
                                    <td style="padding:4px;">
                                        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid #8C5F2A;">
                                            <tr>
                                                <td class="reveal-pad" align="center" style="padding:26px 20px 24px 20px;">

                                                    <div style="font-family:'Jost',Helvetica,Arial,sans-serif; font-size:9px; line-height:1.8; letter-spacing:3.4px; text-transform:uppercase; color:#E3C48C;">
                                                        You are Secret Santa for
                                                    </div>

                                                    <div class="reveal-name" style="padding-top:10px; font-family:'Cormorant Garamond','Playfair Display',Georgia,'Times New Roman',serif; font-size:42px; line-height:1.1; letter-spacing:0.3px; color:#FFF8EA; word-break:break-word;">
                                                        {receiver_html}
                                                    </div>

                                                    <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:16px auto 0 auto;">
                                                        <tr>
                                                            <td style="width:44px; height:1px; font-size:1px; line-height:1px; background-color:#8C5F2A;">&nbsp;</td>
                                                            <td style="padding:0 10px; font-size:10px; line-height:1px; color:#D9B878;">&#10022;</td>
                                                            <td style="width:44px; height:1px; font-size:1px; line-height:1px; background-color:#8C5F2A;">&nbsp;</td>
                                                        </tr>
                                                    </table>

                                                    <div style="padding-top:12px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:12.5px; line-height:1.8; color:#EBD8C7;">
                                                        {REVEAL_COPY}
                                                    </div>

                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>

                            <div style="height:30px; font-size:1px; line-height:1px;">&nbsp;</div>

                            <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:0 auto 26px auto;">
                                <tr>
                                    <td style="width:40px; height:1px; font-size:1px; line-height:1px; background-color:#E0D2B2;">&nbsp;</td>
                                    <td style="padding:0 10px; font-size:9px; line-height:1px; color:#B99A5E;">&#10022;</td>
                                    <td style="width:40px; height:1px; font-size:1px; line-height:1px; background-color:#E0D2B2;">&nbsp;</td>
                                </tr>
                            </table>

                            <!-- ---------- WISHLIST ---------- -->
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#F5F2E5; border:1px solid #E3DCC7; border-left:3px solid #0F3A2B; box-shadow:0 1px 2px rgba(60,50,30,0.05);">
                                <tr>
                                    <td class="card-pad" style="padding:22px 24px 22px 21px;">

                                        <div style="font-family:'Jost',Helvetica,Arial,sans-serif; font-size:9px; line-height:1.8; letter-spacing:3px; text-transform:uppercase; color:#8A6B32;">
                                            <span style="font-size:11px; letter-spacing:0;">&#127873;</span>&nbsp;&nbsp;Wishlist
                                        </div>

                                        <div style="padding-top:10px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:15px; line-height:1.9; color:#313A33; word-break:break-word;">
                                            {wishlist_html}
                                        </div>

                                    </td>
                                </tr>
                            </table>

                            <div style="height:18px; font-size:1px; line-height:1px;">&nbsp;</div>

                            <!-- ---------- PRAYER REQUEST ---------- -->
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#FAF1EA; border:1px solid #EBD9CB; border-left:3px solid #5A1224; box-shadow:0 1px 2px rgba(60,50,30,0.05);">
                                <tr>
                                    <td class="card-pad" style="padding:22px 24px 24px 21px;">

                                        <div style="font-family:'Jost',Helvetica,Arial,sans-serif; font-size:9px; line-height:1.8; letter-spacing:3px; text-transform:uppercase; color:#7A2A3C;">
                                            <span style="font-size:11px; letter-spacing:0;">&#128591;</span>&nbsp;&nbsp;Prayer Request
                                        </div>

                                        <div style="padding-top:6px; font-family:'Cormorant Garamond',Georgia,serif; font-size:13px; line-height:1.7; font-style:italic; color:#9A7A6C;">
                                            {PRAYER_SUBTITLE}
                                        </div>

                                        <div style="padding-top:12px; font-family:'Cormorant Garamond',Georgia,serif; font-size:17px; line-height:1.9; font-style:italic; color:#45302E; word-break:break-word;">
                                            {prayer_html}
                                        </div>

                                    </td>
                                </tr>
                            </table>

                            <!-- ---------- CHRISTMAS QUOTE ---------- -->
                            <div style="height:20px; font-size:1px; line-height:1px;">&nbsp;</div>

                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#F7EFDC; background-image:linear-gradient(180deg,#FAF4E4 0%,#F4EAD2 100%); border:1px solid #E6D5AE; box-shadow:0 1px 2px rgba(60,50,30,0.05);">
                                <tr>
                                    <td class="card-pad" align="center" style="padding:24px 26px 22px 26px;">

                                        <div style="font-family:'Cormorant Garamond',Georgia,serif; font-size:34px; line-height:0.8; color:#C6A15B;">&ldquo;</div>

                                        <div class="quote" style="padding-top:10px; font-family:'Cormorant Garamond',Georgia,serif; font-size:18px; line-height:1.8; font-style:italic; color:#3C4A40;">
                                            {QUOTE}
                                        </div>

                                        <table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:18px auto 0 auto;">
                                            <tr>
                                                <td style="width:30px; height:1px; font-size:1px; line-height:1px; background-color:#DCC79A;">&nbsp;</td>
                                                <td style="padding:0 9px; font-size:8px; line-height:1px; color:#B08D4F;">&#10022;</td>
                                                <td style="width:30px; height:1px; font-size:1px; line-height:1px; background-color:#DCC79A;">&nbsp;</td>
                                            </tr>
                                        </table>

                                        <div style="padding-top:10px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:10.5px; line-height:1.7; letter-spacing:3.2px; text-transform:uppercase; color:#8A6A2A;">
                                            {QUOTE_SOURCE}
                                        </div>

                                    </td>
                                </tr>
                            </table>

                        </td>
                    </tr>

                    <!-- Gold seam -->
                    <tr>
                        <td style="height:1px; font-size:1px; line-height:1px; background-color:#C6A15B;">&nbsp;</td>
                    </tr>

                    <!-- ================= CLOSING ================= -->
                    <tr>
                        <td class="closing-pad" align="center" style="padding:32px 34px 30px 34px; background-color:#0F3A2B; background-image:linear-gradient(158deg,#12402F 0%,#0F3A2B 60%,#0A271F 100%);">

                            <div style="font-size:11px; line-height:1px; letter-spacing:9px; color:#C6A15B;">&#10022;</div>

                            <div style="padding-top:14px; font-family:'Cormorant Garamond','Playfair Display',Georgia,serif; font-size:25px; line-height:1.3; color:#FBF6E9;">
                                {CLOSING_TITLE}
                            </div>

                            <div style="padding-top:12px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:13px; line-height:1.95; color:#CBD9CF;">
                                {CLOSING_COPY}
                            </div>

                            <div style="padding-top:16px; font-family:'Cormorant Garamond',Georgia,serif; font-size:16px; line-height:1.7; font-style:italic; color:#E3C48C;">
                                {CLOSING_SIGNATURE}
                            </div>

                        </td>
                    </tr>

                    <!-- ================= FOOTER ================= -->
                    <tr>
                        <td style="background-color:#0A2620; padding:20px 28px 22px 28px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td align="center">

                                        <div style="font-family:'Jost',Helvetica,Arial,sans-serif; font-size:9px; line-height:1.8; letter-spacing:3.2px; text-transform:uppercase; color:#C6A15B;">
                                            Secret Santa &nbsp;&middot;&nbsp; GBI Seoul
                                        </div>

                                        <div style="padding-top:9px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:11px; line-height:1.8; color:#8FA79B;">
                                            Please keep your match a secret — that is half the joy.
                                        </div>

                                        <div style="padding-top:6px; font-family:'Jost',Helvetica,Arial,sans-serif; font-size:10px; line-height:1.8; color:#5F7A6D;">
                                            Created with <span style="color:#C6A15B;">&#9829;</span> for the GBI Seoul community
                                        </div>

                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                </table>

                <!--[if mso]>
                        </td>
                    </tr>
                </table>
                <![endif]-->

            </td>
        </tr>
    </table>

</body>
</html>
"""
