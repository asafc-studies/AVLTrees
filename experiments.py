import time
import random
import sys
import csv
import math
import matplotlib.pyplot as plt
from AVLTree import AVLTree, AVLNode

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


def _fib_tree_size(h):
    """Node count of the minimal-node (Fibonacci) AVL tree of height h."""
    if h == -1:
        return 0
    if h == 0:
        return 1
    size_prev, size_prev2 = 1, 0  # size(0), size(-1)
    for _ in range(1, h + 1):
        size_prev, size_prev2 = size_prev + size_prev2 + 1, size_prev
    return size_prev


def _build_fibonacci_subtree(tree, h, keys):
    """Recursively builds a minimal-node AVL tree of height h: left subtree has
    height h-1, right subtree has height h-2, so every node has balance factor +1."""
    if h == -1:
        return tree.virtual
    if h == 0:
        node = AVLNode(keys.pop(0), "")
        node.left = tree.virtual
        node.right = tree.virtual
        node.height = 0
        return node

    left = _build_fibonacci_subtree(tree, h - 1, keys)
    node = AVLNode(keys.pop(0), "")
    right = _build_fibonacci_subtree(tree, h - 2, keys)

    node.left, node.right = left, right
    if left.is_real_node():
        left.parent = node
    if right.is_real_node():
        right.parent = node
    node.height = max(left.height, right.height) + 1
    return node


def build_fibonacci_tree(h):
    """Builds the worst-case-shaped (Fibonacci) AVL tree of height h, keys 1..size in-order."""
    tree = AVLTree(is_avl=True)
    n = _fib_tree_size(h)
    keys = list(range(1, n + 1))
    tree.root = _build_fibonacci_subtree(tree, h, keys)
    tree.tree_size = n
    return tree


def _find_critical_leaf(root):
    """Descends into the shorter subtree at every level, landing on the leaf whose
    deletion propagates an imbalance all the way up to the root."""
    node = root
    while node.is_real_node():
        if node.right.is_real_node():
            node = node.right
        elif node.left.is_real_node():
            node = node.left
        else:
            return node
    return None


def experiment_5_fibonacci(heights=(5, 7, 9, 11, 13, 15, 17, 19), cycles=1000):
    """For Fibonacci AVL trees of increasing size, repeatedly deletes and reinserts
    the critical leaf and reports the average insertion climb steps per size."""
    results = []
    for h in heights:
        tree = build_fibonacci_tree(h)
        height = tree.get_height()
        n = tree.size()
        critical_key = _find_critical_leaf(tree.root).key

        total_steps = 0
        for _ in range(cycles):
            node, _ = tree.search(critical_key)
            tree.delete(node)
            tree.insert(critical_key, "")
            total_steps += tree.last_rebalance_steps

        results.append({
            "n": n,
            "log2_n": math.log2(n),
            "height": height,
            "avg_steps": total_steps / cycles,
        })

    print("\n| n (tree size) | log2(n) | height | avg steps per insertion |")
    print("| :--- | :--- | :--- | :--- |")
    for row in results:
        print(f"| {row['n']} | {row['log2_n']:.2f} | {row['height']} | {row['avg_steps']:.2f} |")

    with open("exp5_fibonacci.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["n", "log2_n", "height", "avg_steps"])
        writer.writeheader()
        writer.writerows(results)
    print("\nResults saved to exp5_fibonacci.csv")

    ns = [row["n"] for row in results]
    avg_steps_y = [row["avg_steps"] for row in results]
    heights_y = [row["height"] for row in results]

    plt.figure(figsize=(8, 5))
    plt.plot(ns, avg_steps_y, marker="o", label="avg insertion climb steps")
    plt.plot(ns, heights_y, marker="x", linestyle="--", label="tree height")
    plt.xscale("log")
    plt.xlabel("n (tree size, log scale)")
    plt.ylabel("steps")
    plt.title("Experiment 5: Fibonacci tree delete-reinsert attack")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("experiment5_results.png", dpi=150)
    plt.close("all")
    print("Graph saved to experiment5_results.png")

    return results

if __name__ == "__main__":
    # Set resume=True to continue from saved CSVs, resume=False to start fresh
    # run _all_experiments(resume=True)
    experiment_5_fibonacci()
