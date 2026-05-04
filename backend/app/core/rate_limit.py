import time

WINDOW = 60
LIMIT = 20

_requests = {}

def check(tenant):
    now = time.time()
    window_start = now - WINDOW

    if tenant not in _requests:
        _requests[tenant] = []

    _requests[tenant] = [t for t in _requests[tenant] if t > window_start]

    if len(_requests[tenant]) >= LIMIT:
        return False

    _requests[tenant].append(now)
    return True