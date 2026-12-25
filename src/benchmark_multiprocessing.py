import hashlib
import statistics
import time
from concurrent.futures import ProcessPoolExecutor


def hash_candidates(args):
    algorithm, candidates = args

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
            hash_candidates((algorithm, candidates))
        else:
            with ProcessPoolExecutor(max_workers=workers) as executor:
                tasks = [
                    (algorithm, chunk)
                    for chunk in chunks
                ]
                list(executor.map(hash_candidates, tasks))

        timings.append(time.perf_counter() - start)

    average = statistics.mean(timings)

    return average, len(candidates) / average


def main():
    candidates = [f"test{i:06d}" for i in range(100_000)]

    for algorithm in ("MD5", "SHA1"):
        print(f"\nАлгоритм: {algorithm}")

        for workers in (1, 2, 4):
            average, speed = benchmark(
                algorithm, candidates, workers
            )

            print(
                f"{workers} процесса: "
                f"{average:.6f} сек.; "
                f"{speed:.2f} проверок/сек."
            )


if __name__ == "__main__":
    main()
