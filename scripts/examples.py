"""Create the three example packages. Run from the repository after installation."""

from pathlib import Path
from itt.project import create

PREMISES = {
    "trust": "In this town, everyone can see how much someone trusts you. My best friend's number dropped to zero during lunch.",
    "shadow": "In this town, every shadow has its own secret. Mine started pointing at a house nobody remembers.",
    "mayor": "In this town, you can only speak once a day. I accidentally used my one sentence to tell the mayor a lie.",
}

if __name__ == "__main__":
    for slug, topic in PREMISES.items():
        print(create(Path("examples") / slug, topic=topic))
