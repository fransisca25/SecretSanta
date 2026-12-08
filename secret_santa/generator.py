import random


def secretsanta(participants):
    emails = list(participants.keys())

    if len(emails) < 2:
        raise ValueError("Secret Santa membutuhkan minimal 2 peserta.")

    random.shuffle(emails)

    matches = {}

    for i in range(len(emails)):
        giver_email = emails[i]
        receiver_email = emails[(i + 1) % len(emails)]

        matches[giver_email] = {
            "giver": participants[giver_email]["name"],
            "receiver": participants[receiver_email]["name"],
            "wishlist": participants[receiver_email]["wishlist"],
            "prayer": participants[receiver_email]["prayer"]
        }

    return matches