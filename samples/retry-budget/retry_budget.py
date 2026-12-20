"""T = transient failure, S = success, P = permanent failure."""
import sys


def attempts(events: str, retries: int) -> int:
    for count, event in enumerate(events, 1):
        if event != "T" or count > retries:
            return count
    return len(events)


if __name__ == "__main__":
    print(attempts(sys.argv[1], int(sys.argv[2])))
