from pathlib import Path
from routing import route


def test_contract():
    for case in Path(__file__).with_name("cases.txt").read_text().splitlines():
        *args, expected = case.split()
        assert route(*args) == expected
