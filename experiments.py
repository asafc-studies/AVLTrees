import time
import random
import sys
import csv
import matplotlib.pyplot as plt
from AVLTree import AVLTree

sys.setrecursionlimit(400000)
sys.stdout.reconfigure(encoding='utf-8')


def run_experiment(is_avl, keys_to_insert):
    tree = AVLTree(is_avl=is_avl)
    total_search_time = 0
    total_rotations = 0
    total_height_changes = 0

    start_time = time.perf_counter()
    for key in keys_to_insert:
        _, s_time, rots, h_changes = tree.insert(key, "")
        total_search_time += s_time
        total_rotations += rots
        total_height_changes += h_changes
    end_time = time.perf_counter()

    time_ms = (end_time - start_time) * 1000
    operations = total_search_time + total_rotations + total_height_changes
    tree_height = tree.get_height()

    return time_ms, operations, total_height_changes, total_rotations, tree_height


def print_markdown_table(name, data):
    print(f"\n### {name}")
    print(
        '| גודל העץ n | גובה העץ | מספר הגלגולים | סה"כ שינויי הגובה | זמן ריצה (בפעולות) | זמן ריצה (במילישניות) |'
    )
    print("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for row in data:
        print(
            f"| {row['n']} | {row['h']} | {row['rots']} | {row['hc']} | {row['ops']:.0f} | {row['ms']:.2f} |"
        )


def save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data):
    experiments = [
        ("exp1_bst_sorted", exp1_data),
        ("exp2_avl_sorted", exp2_data),
        ("exp3_bst_random", exp3_data),
        ("exp4_avl_random", exp4_data),
    ]
    for filename, data in experiments:
        with open(f"{filename}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["n", "h", "rots", "hc", "ops", "ms"])
            writer.writeheader()
            writer.writerows(data)
    print("Results saved to CSV files.")


def plot_results(exp1_data, exp2_data, exp3_data, exp4_data):
    datasets = [
        (exp1_data, "ניסוי 1: BST ממוין"),
        (exp2_data, "ניסוי 2: AVL ממוין"),
        (exp3_data, "ניסוי 3: BST אקראי"),
        (exp4_data, "ניסוי 4: AVL אקראי"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("זמן ריצה (מילישניות) כתלות ב-n", fontsize=14)

    for ax, (data, title) in zip(axes.flatten(), datasets):
        ns = [row["n"] for row in data]
        ms = [row["ms"] for row in data]
        ax.plot(ns, ms, marker="o")
        ax.set_title(title)
        ax.set_xlabel("n")
        ax.set_ylabel("זמן ריצה (ms)")
        ax.grid(True)

    plt.tight_layout()
    plt.savefig("experiment_results.png", dpi=150)
    plt.close('all')
    print("\nGraph saved to experiment_results.png")


def load_csv(filename):
    try:
        with open(filename, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return [
                {
                    "n": int(row["n"]),
                    "h": float(row["h"]),
                    "rots": float(row["rots"]),
                    "hc": float(row["hc"]),
                    "ops": float(row["ops"]),
                    "ms": float(row["ms"]),
                }
                for row in reader
            ]
    except FileNotFoundError:
        return []


def run_all_experiments(resume=False):
    ns = [300 * (2**i) for i in range(1, 11)]
    runs = 20

    if resume:
        exp1_data = load_csv("exp1_bst_sorted.csv")
        exp2_data = load_csv("exp2_avl_sorted.csv")
        exp3_data = load_csv("exp3_bst_random.csv")
        exp4_data = load_csv("exp4_avl_random.csv")
    else:
        exp1_data, exp2_data, exp3_data, exp4_data = [], [], [], []

    completed_ns = {
        "exp3": {row["n"] for row in exp3_data},
        "exp4": {row["n"] for row in exp4_data},
        "exp2": {row["n"] for row in exp2_data},
        "exp1": {row["n"] for row in exp1_data},
    }

    # Exp 3: random BST
    print("\n--- Experiment 3: BST random ---")
    for n in ns:
        if n in completed_ns["exp3"]:
            print(f"  Skipping n={n} (already done)")
            continue
        sorted_keys = list(range(1, n + 1))
        e3_ms, e3_ops, e3_hc, e3_rots, e3_h = 0, 0, 0, 0, 0
        for _ in range(runs):
            shuffled = sorted_keys.copy()
            random.shuffle(shuffled)
            t_ms, t_ops, hc, rots, h = run_experiment(False, shuffled)
            e3_ms += t_ms; e3_ops += t_ops; e3_hc += hc; e3_rots += rots; e3_h += h
        exp3_data.append({"n": n, "h": e3_h/runs, "rots": e3_rots/runs, "hc": e3_hc/runs, "ops": e3_ops/runs, "ms": e3_ms/runs})
        save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data)
        plot_results(exp1_data, exp2_data, exp3_data, exp4_data)
        print(f"  Finished n={n}")

    # Exp 4: random AVL
    print("\n--- Experiment 4: AVL random ---")
    for n in ns:
        if n in completed_ns["exp4"]:
            print(f"  Skipping n={n} (already done)")
            continue
        sorted_keys = list(range(1, n + 1))
        e4_ms, e4_ops, e4_hc, e4_rots, e4_h = 0, 0, 0, 0, 0
        for _ in range(runs):
            shuffled = sorted_keys.copy()
            random.shuffle(shuffled)
            t_ms, t_ops, hc, rots, h = run_experiment(True, shuffled)
            e4_ms += t_ms; e4_ops += t_ops; e4_hc += hc; e4_rots += rots; e4_h += h
        exp4_data.append({"n": n, "h": e4_h/runs, "rots": e4_rots/runs, "hc": e4_hc/runs, "ops": e4_ops/runs, "ms": e4_ms/runs})
        save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data)
        plot_results(exp1_data, exp2_data, exp3_data, exp4_data)
        print(f"  Finished n={n}")

    # Exp 2: sorted AVL
    print("\n--- Experiment 2: AVL sorted ---")
    for n in ns:
        if n in completed_ns["exp2"]:
            print(f"  Skipping n={n} (already done)")
            continue
        sorted_keys = list(range(1, n + 1))
        t_ms, t_ops, hc, rots, h = run_experiment(True, sorted_keys)
        exp2_data.append({"n": n, "h": h, "rots": rots, "hc": hc, "ops": t_ops, "ms": t_ms})
        save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data)
        plot_results(exp1_data, exp2_data, exp3_data, exp4_data)
        print(f"  Finished n={n}")

    # Exp 1: sorted BST (slow, O(n²), runs last)
    print("\n--- Experiment 1: BST sorted (slow!) ---")
    for n in ns:
        if n in completed_ns["exp1"]:
            print(f"  Skipping n={n} (already done)")
            continue
        sorted_keys = list(range(1, n + 1))
        t_ms, t_ops, hc, rots, h = run_experiment(False, sorted_keys)
        exp1_data.append({"n": n, "h": h, "rots": rots, "hc": hc, "ops": t_ops, "ms": t_ms})
        save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data)
        plot_results(exp1_data, exp2_data, exp3_data, exp4_data)
        print(f"  Finished n={n}")

    print_markdown_table("ניסוי 1: עץ חיפוש בינארי - מפתחות ממוינים", exp1_data)
    print_markdown_table("ניסוי 2: עץ AVL - מפתחות ממוינים", exp2_data)
    print_markdown_table("ניסוי 3: עץ חיפוש בינארי - סדר אקראי (ממוצע)", exp3_data)
    print_markdown_table("ניסוי 4: עץ AVL - סדר אקראי (ממוצע)", exp4_data)

    save_to_csv(exp1_data, exp2_data, exp3_data, exp4_data)
    plot_results(exp1_data, exp2_data, exp3_data, exp4_data)


def experiment_5_deletions():
    """מוכיח שעלות שינויי הגובה בהכנסה מפסיקה להיות O(1) כשיש מחיקות"""
    print("\n### שאלה 5 - ניסוי מחיקות והכנסות")
    tree = AVLTree(True)
    # נבנה עץ בינארי שלם וחוקי
    n = 1023  # עץ בעומק 9
    for i in range(1, n + 1):
        tree.insert(i, "")

    print(f"Initial tree built with {n} nodes.")
    total_height_changes_in_inserts = 0
    k = 1000  # נבצע 1000 זוגות של מחיקה והכנסה מחדש

    for _ in range(k):
        # מוחקים את העלה הכי ימני
        max_node = tree.get_root()
        while max_node.right.is_real_node():
            max_node = max_node.right
        tree.delete(max_node)

        # מכניסים אותו בחזרה וסופרים רק את שינויי הגובה של ההכנסה!
        _, _, _, hc = tree.insert(max_node.key, "")
        print(f"Height changes in this insert: {hc}")
        total_height_changes_in_inserts += hc

    print(
        f"Total height changes in inserts after {k} alternating deletes and inserts: {total_height_changes_in_inserts}"
    )
    avg_hc_per_insert = total_height_changes_in_inserts / k
    print(f"After alternating {k} deletes and inserts:")
    print(f"Average height changes PER INSERT: {avg_hc_per_insert}")
    print(
        "Conclusion: The amortized cost of balancing (height changes) during insert is NO LONGER O(1)."
    )


if __name__ == "__main__":
    # Set resume=True to continue from saved CSVs, resume=False to start fresh
    run_all_experiments(resume=False)
    # experiment_5_deletions()
