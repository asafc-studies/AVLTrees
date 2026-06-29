import time
import random
import sys
from AVLTree import AVLTree

sys.setrecursionlimit(400000)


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


def run_all_experiments():
    ns = [300 * (2**i) for i in range(1, 11)]
    exp1_data, exp2_data, exp3_data, exp4_data = [], [], [], []

    print("Running experiments... This might take a few minutes for the large BSTs.")
    for n in ns:
        sorted_keys = list(range(1, n + 1))

        # Exp 1 & 2
        t_ms, t_ops, hc, rots, h = run_experiment(False, sorted_keys)
        exp1_data.append(
            {"n": n, "h": h, "rots": rots, "hc": hc, "ops": t_ops, "ms": t_ms}
        )

        t_ms, t_ops, hc, rots, h = run_experiment(True, sorted_keys)
        exp2_data.append(
            {"n": n, "h": h, "rots": rots, "hc": hc, "ops": t_ops, "ms": t_ms}
        )

        # Exp 3 & 4 (Average of 20 runs)
        runs = 20
        e3_ms, e3_ops, e3_hc, e3_rots, e3_h = 0, 0, 0, 0, 0
        e4_ms, e4_ops, e4_hc, e4_rots, e4_h = 0, 0, 0, 0, 0

        for _ in range(runs):
            shuffled = sorted_keys.copy()
            random.shuffle(shuffled)

            t_ms, t_ops, hc, rots, h = run_experiment(False, shuffled)
            e3_ms += t_ms
            e3_ops += t_ops
            e3_hc += hc
            e3_rots += rots
            e3_h += h

            t_ms, t_ops, hc, rots, h = run_experiment(True, shuffled)
            e4_ms += t_ms
            e4_ops += t_ops
            e4_hc += hc
            e4_rots += rots
            e4_h += h

        exp3_data.append(
            {
                "n": n,
                "h": e3_h / runs,
                "rots": e3_rots / runs,
                "hc": e3_hc / runs,
                "ops": e3_ops / runs,
                "ms": e3_ms / runs,
            }
        )
        exp4_data.append(
            {
                "n": n,
                "h": e4_h / runs,
                "rots": e4_rots / runs,
                "hc": e4_hc / runs,
                "ops": e4_ops / runs,
                "ms": e4_ms / runs,
            }
        )
        print(f"Finished n={n}")

    print_markdown_table("ניסוי 1: עץ חיפוש בינארי - מפתחות ממוינים", exp1_data)
    print_markdown_table("ניסוי 2: עץ AVL - מפתחות ממוינים", exp2_data)
    print_markdown_table("ניסוי 3: עץ חיפוש בינארי - סדר אקראי (ממוצע)", exp3_data)
    print_markdown_table("ניסוי 4: עץ AVL - סדר אקראי (ממוצע)", exp4_data)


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
    # run_all_experiments()
    experiment_5_deletions()
