"""
Домашнє завдання — Порівняння алгоритмів пошуку підрядка.

Завдання:
    Порівняти ефективність алгоритмів пошуку підрядка — Боєра-Мура,
    Кнута-Морріса-Пратта та Рабіна-Карпа — на основі двох текстових файлів.
    За допомогою timeit виміряти час виконання кожного алгоритму для двох
    видів підрядків: існуючого та вигаданого. На основі результатів визначити
    найшвидший алгоритм для кожного тексту окремо та в цілому.
"""

import timeit
from collections.abc import Callable


# ─ Boyer-Moore

def build_shift_table(pattern: str) -> dict[str, int]:
    table: dict[str, int] = {}
    length = len(pattern)
    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1
    table.setdefault(pattern[-1], length)
    return table


def boyer_moore(text: str, pattern: str) -> int:
    shift_table = build_shift_table(pattern)
    i = 0
    while i <= len(text) - len(pattern):
        j = len(pattern) - 1
        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1
        if j < 0:
            return i
        i += shift_table.get(text[i + len(pattern) - 1], len(pattern))
    return -1


# ─ Knuth-Morris-Pratt

def compute_lps(pattern: str) -> list[int]:
    lps: list[int] = [0] * len(pattern)
    length = 0
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    return lps


def kmp(text: str, pattern: str) -> int:
    lps = compute_lps(pattern)
    i = j = 0
    while i < len(text):
        if text[i] == pattern[j]:
            i += 1
            j += 1
        elif j:
            j = lps[j - 1]
        else:
            i += 1
        if j == len(pattern):
            return i - j
    return -1


# ─ Rabin-Karp

def rabin_karp(text: str, pattern: str) -> int:
    BASE = 256
    MOD = 101
    n, m = len(text), len(pattern)
    if m > n:
        return -1
    h = pow(BASE, m - 1, MOD)
    p_hash = t_hash = 0
    for i in range(m):
        p_hash = (BASE * p_hash + ord(pattern[i])) % MOD
        t_hash = (BASE * t_hash + ord(text[i])) % MOD
    for i in range(n - m + 1):
        if p_hash == t_hash:
            if text[i : i + m] == pattern:
                return i
        if i < n - m:
            t_hash = (BASE * (t_hash - ord(text[i]) * h) + ord(text[i + m])) % MOD
            if t_hash < 0:
                t_hash += MOD
    return -1


# ─ Load files

def load_text(path: str) -> str:
    for enc in ("utf-8", "cp1251"):
        try:
            with open(path, encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode {path}")


TEXT1 = load_text("стаття 1.txt")
TEXT2 = load_text("стаття 2.txt")

# ─ Substrings
# Article 1: algorithms, sorting, programming language libraries
EXISTING_1 = "алгоритми"            # present in the text
FICTIONAL_1 = "квантовий комп'ютер"  # not present in the text

# Article 2: recommendation system, social network, data structures
EXISTING_2 = "рекомендаційної"      # present in the text
FICTIONAL_2 = "нейронна мережа"      # not present in the text

REPEAT = 1000

SearchFunc = Callable[[str, str], int]


# ─ Benchmark

def bench(func: SearchFunc, text: str, pattern: str, repeat: int = REPEAT) -> float:
    return timeit.timeit(lambda: func(text, pattern), number=repeat)


def run_benchmarks() -> dict[str, dict[str, tuple[float, float]]]:
    algorithms: list[tuple[str, SearchFunc]] = [
        ("Boyer-Moore", boyer_moore),
        ("KMP", kmp),
        ("Rabin-Karp", rabin_karp),
    ]

    cases: list[tuple[str, str, str, str]] = [
        ("Стаття 1", TEXT1, EXISTING_1, FICTIONAL_1),
        ("Стаття 2", TEXT2, EXISTING_2, FICTIONAL_2),
    ]

    results: dict[str, dict[str, tuple[float, float]]] = {}

    for article_name, text, existing, fictional in cases:
        print(f"\n{'=' * 60}")
        print(f"{article_name}")
        print(f"  існуючий підрядок : «{existing}»")
        print(f"  вигаданий підрядок: «{fictional}»")
        print(f"{'=' * 60}")
        print(f"{'Алгоритм':<20} {'Існуючий (с)':>15} {'Вигаданий (с)':>15}")
        print(f"{'-' * 52}")
        results[article_name] = {}
        for algo_name, algo_func in algorithms:
            t_exist = bench(algo_func, text, existing)
            t_fake = bench(algo_func, text, fictional)
            results[article_name][algo_name] = (t_exist, t_fake)
            print(f"{algo_name:<20} {t_exist:>15.6f} {t_fake:>15.6f}")

    # ─ Per-article winner
    print(f"\n{'=' * 60}")
    print("ВИСНОВКИ")
    print(f"{'=' * 60}")

    overall_times: dict[str, float] = {name: 0.0 for name, _ in algorithms}

    for article_name, algo_dict in results.items():
        best_exist = min(algo_dict, key=lambda a, _d=algo_dict: _d[a][0])  # type: ignore[misc]
        best_fake = min(algo_dict, key=lambda a, _d=algo_dict: _d[a][1])   # type: ignore[misc]
        total_times = {a: sum(t) for a, t in algo_dict.items()}
        best_total = min(total_times, key=lambda a, _tt=total_times: _tt[a])  # type: ignore[misc]
        for a, t in total_times.items():
            overall_times[a] += t
        print(f"\n{article_name}:")
        print(f"  Найшвидший для існуючого підрядка  → {best_exist}")
        print(f"  Найшвидший для вигаданого підрядка → {best_fake}")
        print(f"  Найшвидший загалом (сума)          → {best_total}")

    overall_winner = min(overall_times, key=lambda a: overall_times[a])
    print(f"\nЗАГАЛЬНИЙ найшвидший алгоритм (обидві статті): {overall_winner}")
    print("  " + "  ".join(f"{a}: {t:.6f}с" for a, t in overall_times.items()))

    return results


if __name__ == "__main__":
    run_benchmarks()
