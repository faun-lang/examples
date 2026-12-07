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


def numbers(size, output):
    """`size` whole numbers below a billion, a line each."""
    chance = random.Random(4)
    for _ in range(size):
        output.write(b"%d\n" % chance.randrange(1_000_000_000))


def shapes(size, output):
    """`size` lines describing shapes, one in a hundred of them badly."""
    chance = random.Random(5)
    for _ in range(size):
        a, b = chance.randint(1, 1000), chance.randint(1, 1000)
        good = [f"square {a}", f"rectangle {a} {b}", f"triangle {a} {b}"]
        bad = [f"rectangle {a}", f"circle {a}", "square big", f"square {a} {b}"]
        lines = bad if chance.random() < 0.01 else good
        output.write((chance.choice(lines) + "\n").encode())


def runs(size, output):
    """`size` lines of runs of letters, most of them short."""
    chance = random.Random(6)
    for _ in range(size):
        letters = chance.choices("abcd", k=20)
        line = "".join(letter * int(1 / (chance.random() + 0.02)) for letter in letters)
        output.write((line + "\n").encode())


def sums(size, output):
    """`size` sums to work out, one in a hundred of them malformed."""
    chance = random.Random(7)

    def written(depth):
        if depth == 0 or chance.random() < 0.2:
            return str(chance.randint(0, 99))
        left, right = written(depth - 1), written(depth - 1)
        operator = chance.choice("+-*")
        # Products are kept to small numbers, so that none overflows.
        if operator == "*":
            return f"{chance.randint(2, 9)} * ({right})"
        return chance.choice(["{} {} {}", "({} {} {})"]).format(left, operator, right)

    for _ in range(size):
        line = written(4)
        if chance.random() < 0.01:
            line += chance.choice([" +", ")", " 7", " * * 2"])
        output.write((line + "\n").encode())


def orders(size, output):
    """`size` orders of an item, a quantity and a price, one in twenty wrong."""
    chance = random.Random(8)
    for _ in range(size):
        item = chance.choice(["apple", "banana", "cherry"])
        quantity, price = chance.randint(1, 50), chance.randint(10, 999)
        order = f"{item} {quantity} {price}"
        if chance.random() < 0.05:
            order = chance.choice(
                [
                    f"durian {quantity} {price}",
                    f"{item} some {price}",
                    f"{item} {quantity} 3.50",
                    f"{item} {quantity + 100} {price}",
                    f"{item} {quantity}",
                ]
            )
        output.write((order + "\n").encode())


GENERATORS = {
    "words": words,
    "users": users,
    "noise": noise,
    "numbers": numbers,
    "shapes": shapes,
    "runs": runs,
    "sums": sums,
    "orders": orders,
}
