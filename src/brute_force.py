import hashlib
import itertools
import string
import time

from src.hash_cracker import check_password


def generate_candidates(alphabet, max_length):
    for length in range(1, max_length + 1):
        for combination in itertools.product(alphabet, repeat=length):
            yield "".join(combination)


def brute_force(
    algorithm,
    target_hash,
    alphabet=string.digits,
    max_length=4,
    time_limit=10
):
    start_time = time.perf_counter()
    attempts = 0

    for candidate in generate_candidates(alphabet, max_length):
        elapsed = time.perf_counter() - start_time

        if elapsed >= time_limit:
            return {
                "found": False,
                "password": None,
                "attempts": attempts,
                "time_seconds": elapsed,
                "status": "time_limit",
            }

        attempts += 1

        if check_password(algorithm, candidate, target_hash):
            elapsed = time.perf_counter() - start_time
            return {
                "found": True,
                "password": candidate,
                "attempts": attempts,
                "time_seconds": elapsed,
                "status": "found",
            }

    elapsed = time.perf_counter() - start_time

    return {
        "found": False,
        "password": None,
        "attempts": attempts,
        "time_seconds": elapsed,
        "status": "exhausted",
    }


if __name__ == "__main__":
    test_hash = hashlib.md5(b"123").hexdigest()

    result = brute_force(
        algorithm="MD5",
        target_hash=test_hash,
        alphabet="0123456789",
        max_length=3,
        time_limit=10,
    )

    print("Результат полного перебора")
    print("Статус:", result["status"])
    print("Найденный пароль:", result["password"])
    print("Количество проверок:", result["attempts"])
    print("Время:", round(result["time_seconds"], 6), "сек.")
