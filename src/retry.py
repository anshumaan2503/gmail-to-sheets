import time


def retry(call, retries=3, delay=1):
    last_error = None

    for attempt in range(retries):
        try:
            return call()
        except Exception as e:
            last_error = e
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))

    raise last_error
