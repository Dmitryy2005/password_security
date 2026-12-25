import csv
import hashlib
import time
from pathlib import Path

import bcrypt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError


BASE_DIR = Path(__file__).resolve().parent.parent
HASH_FILE = BASE_DIR / "data" / "hashes.txt"
RESULT_FILE = BASE_DIR / "results" / "results.csv"
WORDLIST_FILE = BASE_DIR / "data" / "wordlist.txt"

password_hasher = PasswordHasher()


def load_hashes():
    records = []

    with HASH_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            algorithm, level, hash_value = line.strip().split("|", 2)
            records.append({
                "algorithm": algorithm,
                "level": level,
                "hash": hash_value,
            })

    return records


def load_candidates():
    if not WORDLIST_FILE.exists():
        return []

    with WORDLIST_FILE.open("r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def check_password(algorithm, candidate, target_hash):
    password_bytes = candidate.encode("utf-8")

    if algorithm == "MD5":
        calculated = hashlib.md5(password_bytes).hexdigest()
        return calculated == target_hash

    if algorithm == "SHA1":
        calculated = hashlib.sha1(password_bytes).hexdigest()
        return calculated == target_hash

    if algorithm == "BCRYPT":
        return bcrypt.checkpw(
            password_bytes,
            target_hash.encode("utf-8")
        )

    if algorithm == "ARGON2":
        try:
            return password_hasher.verify(target_hash, candidate)
        except (VerifyMismatchError, VerificationError, ValueError):
            return False

    raise ValueError(f"Неизвестный алгоритм: {algorithm}")


def search_hash(record, candidates):
    start_time = time.perf_counter()
    attempts = 0
    found_password = None

    for candidate in candidates:
        attempts += 1

        if check_password(
            record["algorithm"],
            candidate,
            record["hash"]
        ):
            found_password = candidate
            break

    elapsed = time.perf_counter() - start_time

    return {
        "algorithm": record["algorithm"],
        "level": record["level"],
        "hash": record["hash"],
        "found": found_password is not None,
        "password": found_password or "",
        "attempts": attempts,
        "time_seconds": round(elapsed, 6),
        "speed": round(attempts / elapsed, 2) if elapsed > 0 else 0,
    }


def save_results(results):
    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)

    fields = [
        "algorithm",
        "level",
        "hash",
        "found",
        "password",
        "attempts",
        "time_seconds",
        "speed",
    ]

    with RESULT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)


def main():
    records = load_hashes()
    candidates = load_candidates()

    if not candidates:
        print("Словарь пуст. Добавьте тестовые пароли в data/wordlist.txt")
        return

    print(f"Загружено хэшей: {len(records)}")
    print(f"Загружено кандидатов: {len(candidates)}")
    print("-" * 60)

    results = []

    for record in records:
        print(
            f"\nАлгоритм: {record['algorithm']} | "
            f"Уровень: {record['level']}"
        )

        result = search_hash(record, candidates)
        results.append(result)

        if result["found"]:
            print(f"Пароль найден: {result['password']}")
        else:
            print("Пароль не найден в словаре")

        print(f"Проверок: {result['attempts']}")
        print(f"Время: {result['time_seconds']} сек.")
        print(f"Скорость: {result['speed']} проверок/сек.")

    save_results(results)
    print(f"\nРезультаты сохранены: {RESULT_FILE}")


if __name__ == "__main__":
    main()
