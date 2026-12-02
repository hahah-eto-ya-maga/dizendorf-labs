"""ЛР №5. Байесовское распознавание для двух классов, вариант 2."""
import argparse
import csv
import math
from pathlib import Path
from statistics import NormalDist

from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "lab5/output"
A, B = -3.0, -1.0
NORMAL = NormalDist(-0.5, 1)
PRIOR = 0.5


def read_sample(path):
    values = list(map(float, path.read_text(encoding="utf-8-sig").split()))
    if len(values) != 200 or not all(map(math.isfinite, values)):
        raise ValueError(f"{path}: требуются 200 конечных чисел")
    return values


def classify(x):
    # Для варианта 2 высота равномерной плотности превышает максимум нормальной.
    return 1 if A <= x <= B else 2


def plot(path):
    fig = Figure(figsize=(8, 4), layout="constrained")
    ax = fig.subplots()
    xs = [i / 100 for i in range(-500, 351)]
    ax.plot(xs, [NORMAL.pdf(x) for x in xs], color="#ac422d", label="K₂ · нормальная")
    ax.hlines(0, xs[0], A, color="#175f81")
    ax.hlines(0, B, xs[-1], color="#175f81")
    ax.hlines(1 / (B - A), A, B, color="#175f81", linewidth=2.5, label="K₁ · равномерная")
    ax.vlines([A, B], 0, 0.5, colors="#175f81", linestyles="dotted")
    overlap = [x for x in xs if A <= x <= B]
    ax.fill_between(overlap, [NORMAL.pdf(x) for x in overlap], color="#e9b65e",
                    alpha=0.65, label="Ошибка при истинном K₂")
    ax.set(xlabel="Значение признака x", ylabel="Плотность", xlim=(xs[0], xs[-1]), ylim=(-0.012, 0.56))
    ax.set_xticks(range(-5, 4))
    ax.legend(loc="upper right", frameon=False)
    fig.savefig(path, dpi=180)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uniform", type=Path, default=ROOT / "lab2/output/lab2_2026-09-22_18-57-05.txt")
    parser.add_argument("--normal", type=Path, default=ROOT / "lab3/output/samples.txt")
    args = parser.parse_args()
    groups = [read_sample(args.uniform), read_sample(args.normal)]
    if not all(A <= x <= B for x in groups[0]):
        raise ValueError("Выборка ЛР №2 содержит числа вне отрезка варианта 2.")
    OUTPUT.mkdir(exist_ok=True)
    counts = [[0, 0], [0, 0]]
    with (OUTPUT / "predictions.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Номер в выборке", "x", "Истинный класс", "Решение", "Ошибка"])
        for actual, values in enumerate(groups, start=1):
            for i, x in enumerate(values, start=1):
                predicted = classify(x)
                counts[actual-1][predicted-1] += 1
                writer.writerow([i, x, actual, predicted, int(actual != predicted)])
    errors = counts[0][1] + counts[1][0]
    total = sum(map(len, groups))
    theory = PRIOR * (NORMAL.cdf(B) - NORMAL.cdf(A))
    report = (f"ЛР №5. Байесовское распознавание. Вариант 2\n"
              f"K₁: {args.uniform.name}\nK₂: {args.normal.name}\n"
              f"Правило: K₁ при −3 ≤ x ≤ −1, иначе K₂.\n"
              f"Истинный класс / решение     K₁   K₂\n"
              f"K₁                         {counts[0][0]:4} {counts[0][1]:4}\n"
              f"K₂                         {counts[1][0]:4} {counts[1][1]:4}\n"
              f"Теоретическая вероятность ошибки: {theory:.4%}\n"
              f"Ошибки на выборке: {errors}/{total} = {errors/total:.2%}\n"
              f"Верные решения: {total-errors}/{total} = {1-errors/total:.2%}\n")
    (OUTPUT / "results.txt").write_text(report, encoding="utf-8")
    plot(OUTPUT / "densities.png")
    print(report)


if __name__ == "__main__":
    main()
