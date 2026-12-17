from pathlib import Path
from retry_budget import attempts


def test_traces():
    for line in Path(__file__).with_name("cases.txt").read_text().splitlines():
        trace, retries, expected = line.split()
        assert attempts(trace, int(retries)) == int(expected)
