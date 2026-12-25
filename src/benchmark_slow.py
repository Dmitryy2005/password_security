import time
import statistics
import bcrypt
from argon2 import PasswordHasher


PASSWORD = "benchmark_password"
REPEATS = 5
CHECKS = 5


def measure_bcrypt():
    target = bcrypt.hashpw(
        PASSWORD.encode(),
        bcrypt.gensalt(rounds=10)
    )

    timings = []

    for _ in range(REPEATS):
        start = time.perf_counter()

        for _ in range(CHECKS):
            bcrypt.checkpw(PASSWORD.encode(), target)

        timings.append(time.perf_counter() - start)

    return timings


def measure_argon2():
    hasher = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=2
    )

    target = hasher.hash(PASSWORD)
    timings = []

    for _ in range(REPEATS):
        start = time.perf_counter()

        for _ in range(CHECKS):
            hasher.verify(target, PASSWORD)

        timings.append(time.perf_counter() - start)

    return timings


def show_result(name, timings):
    average = statistics.mean(timings)
    speed = CHECKS / average

    print(f"\nАлгоритм: {name}")
    print(f"Проверок за повтор: {CHECKS}")
    print(f"Повторов: {REPEATS}")
    print(f"Среднее время: {average:.6f} сек.")
    print(f"Среднее время одной проверки: {average / CHECKS:.6f} сек.")
    print(f"Скорость: {speed:.2f} проверок/сек.")


if __name__ == "__main__":
    show_result("bcrypt", measure_bcrypt())
    show_result("Argon2", measure_argon2())
