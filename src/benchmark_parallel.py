import hashlib
import statistics
import time
from concurrent.futures import ThreadPoolExecutor


def hash_candidates(algorithm, candidates):
    hash_function = {
        "MD5": hashlib.md5,
        "SHA1": hashlib.sha1,
    }[algorithm]

    for candidate in candidates:
        hash_function(candidate.encode("utf-8")).hexdigest()


def benchmark(algorithm, candidates, workers, repeats=5):
    timings = []

    chunks = [
        candidates[i::workers]
        for i in range(workers)
    ]

    for _ in range(repeats):
        start = time.perf_counter()

        if workers == 1:
            hash_candidates(algorithm, candidates)
        else:
            with ThreadPoolExecutor(max_workers=workers) as executor:
                futures = [
                    executor.submit(hash_candidates, algorithm, chunk)
                    for chunk in chunks
                ]
                for future in futures:
                    future.result()

        timings.append(time.perf_counter() - start)

    average = statistics.mean(timings)

    return {
        "algorithm": algorithm,
        "workers": workers,
        "candidates": len(candidates),
        "average_seconds": average,
        "speed": len(candidates) / average,
        "min_seconds": min(timings),
        "max_seconds": max(timings),
    }


def main():
    candidates = [f"test{i:06d}" for i in range(100_000)]

    for algorithm in ("MD5", "SHA1"):
        print(f"\nАлгоритм: {algorithm}")

        for workers in (1, 2, 4):
            result = benchmark(algorithm, candidates, workers)

            print(
                f"{workers} поток(а): "
                f"среднее время {result['average_seconds']:.6f} сек.; "
                f"скорость {result['speed']:.2f} проверок/сек."
            )


if __name__ == "__main__":
    main()
