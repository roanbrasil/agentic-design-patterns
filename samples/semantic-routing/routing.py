"""Offline routing for normalized hotel events."""
import sys


def route(tenant, status, distance, subscribers, source):
    if tenant != "blue":
        return "denied"
    targets = subscribers if status == "closed" else "audit"
    action = "invalidate" if status == "open" and int(distance) <= 3 else "keep"
    return f"{targets}:{action}:{source}"


if __name__ == "__main__":
    print(route(*sys.argv[1:]))
