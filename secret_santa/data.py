import pandas as pd


REQUIRED_COLUMNS = [
    "Email address",
    "Name",
    "Wishlist"
]

# CSV peserta memakai "Prayer Request"; CSV lama memakai "Prayer Points".
# Keduanya didukung supaya file yang sudah ada tetap bisa dibaca.
PRAYER_COLUMN_ALIASES = (
    "Prayer Request",
    "Prayer Points"
)


def data_retriever(csv_path):
    # utf-8-sig: aman untuk file tanpa BOM maupun hasil ekspor Excel
    df = pd.read_csv(csv_path, encoding="utf-8-sig")

    prayer_column = next(
        (
            column
            for column in PRAYER_COLUMN_ALIASES
            if column in df.columns
        ),
        None
    )

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if prayer_column is None:
        missing_columns.append("Prayer Request")

    if missing_columns:
        raise ValueError(
            "CSV tidak memiliki kolom berikut:\n"
            + "\n".join(missing_columns)
        )

    df = df[REQUIRED_COLUMNS + [prayer_column]].copy()

    df = df.rename(
        columns={
            "Email address": "email",
            "Name": "name",
            "Wishlist": "wishlist",
            prayer_column: "prayer"
        }
    )

    # Buang baris yang email atau namanya kosong
    df = df.dropna(subset=["email", "name"])

    participants = {}

    for _, row in df.iterrows():

        email = str(row["email"]).strip()
        name = str(row["name"]).strip()

        if not email or not name:
            continue

        participants[email] = {
            "name": name,
            "wishlist": (
                ""
                if pd.isna(row["wishlist"])
                else str(row["wishlist"])
            ),
            "prayer": (
                ""
                if pd.isna(row["prayer"])
                else str(row["prayer"])
            )
        }

    if len(participants) < 2:
        raise ValueError(
            "Secret Santa membutuhkan minimal 2 peserta."
        )

    return participants