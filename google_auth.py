from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]


BASE_DIR = Path(__file__).resolve().parent

CLIENT_SECRET_FILE = (
    BASE_DIR / "credentials.json"
)


def login_with_google():

    if not CLIENT_SECRET_FILE.exists():

        raise FileNotFoundError(
            "credentials.json tidak ditemukan.\n\n"
            "Download OAuth credentials dari "
            "Google Cloud Console dan letakkan "
            "di folder utama project."
        )

    flow = (
        InstalledAppFlow
        .from_client_secrets_file(
            CLIENT_SECRET_FILE,
            SCOPES
        )
    )

    credentials = (
        flow.run_local_server(
            port=0
        )
    )

    return credentials