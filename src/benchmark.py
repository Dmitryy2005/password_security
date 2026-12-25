import hashlib
import statistics
import time


def benchmark(algorithm, candidates, repeats=5):
    timings = []

    hash_function = {
        "MD5": hashlib.md5,
        "SHA1": hashlib.sha1,
    }[algorithm]

    for _ in range(repeats):
        start = time.perf_counter()

        for candidate in candidates:
            hash_function(candidate.encode("utf-8")).hexdigest()

        elapsed = time.perf_counter() - start
        timings.append(elapsed)

    average = statistics.mean(timings)
    speed = len(candidates) / average

    return {
        "algorithm": algorithm,
        "candidates": len(candidates),
        "repeats": repeats,
        "average_seconds": average,
        "speed": speed,
        "min_seconds": min(timings),
        "max_seconds": max(timings),
    }


def main():
    candidates = [f"test{i:06d}" for i in range(100_000)]

    for algorithm in ("MD5", "SHA1"):
        result = benchmark(algorithm, candidates)

        print(f"\nАлгоритм: {result['algorithm']}")
        print(f"Кандидатов за один запуск: {result['candidates']}")
        print(f"Повторов: {result['repeats']}")
        print(f"Среднее время: {result['average_seconds']:.6f} сек.")
        print(f"Минимальное время: {result['min_seconds']:.6f} сек.")
        print(f"Максимальное время: {result['max_seconds']:.6f} сек.")
        print(f"Средняя скорость: {result['speed']:.2f} проверок/сек.")


if __name__ == "__main__":
    main()
