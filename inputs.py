"""The inputs programs read, made the same every time from a seed. Each
function writes one at a size to a file."""

import json
import random
import string


def words(size, output):
    """A text of `size` words, a few of them very frequent and most rare, as
    in a language, with capitals and punctuation."""
    chance = random.Random(1)
    vocabulary = [
        "".join(chance.choices(string.ascii_lowercase, k=chance.randint(2, 11)))
        for _ in range(50_000)
    ]
    for _ in range(0, size, 10):
        # Raising a uniform number to a power crowds the choices at the front.
        line = [
            vocabulary[int(len(vocabulary) * chance.random() ** 4)] for _ in range(10)
        ]
        line[0] = line[0].capitalize()
        line[chance.randrange(9)] += ","
        output.write((" ".join(line) + ".\n").encode())


def users(size, output):
    """A JSON array of `size` users, spaced as a person would space it."""
    chance = random.Random(2)
    output.write(b"[\n")
    for number in range(size):
        name = "".join(chance.choices(string.ascii_lowercase, k=8)).capitalize()
        user = {
            "id": number,
            "name": name,
            "email": f"{name.lower()}@example.com",
            "active": chance.random() < 0.5,
            "manager": None if number == 0 else chance.randrange(number),
            "bio": f'Says "hi",\nthen\tleaves by C:\\{name}',
            "scores": [chance.randint(-1000, 1000) for _ in range(8)],
            "address": {"street": f"{number} Main St", "city": "Toronto"},
            "tags": chance.sample(["admin", "beta", "staff", "trial", "vip"], 2),
        }
        end = ",\n" if number + 1 < size else "\n"
        output.write(("  " + json.dumps(user) + end).encode())
    output.write(b"]\n")


def noise(size, output):
    """`size` random bytes."""
    chance = random.Random(3)
    while size > 0:
        output.write(chance.randbytes(min(size, 1 << 20)))
        size -= 1 << 20


GENERATORS = {"words": words, "users": users, "noise": noise}
