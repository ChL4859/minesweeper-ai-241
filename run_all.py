import subprocess, sys

def run_script(label, script, args):
    print(f"\n--- {label} ---")
    subprocess.run([sys.executable, script] + args, check=True)

def main():
    trials = 100
    episodes = 300
    difficulties = [
        ("Easy", 9, 10),
        ("Medium", 16, 40),
        ("Hard", 22, 99),
    ]

    for name, n, mines in difficulties:
        print(f"\n\n=== {name} ===")
        base = [str(n), str(mines), str(trials)]

        run_script("Approx Q", "run_approx_q.py", base + [str(episodes)])
        run_script("Z3 + Random", "run_z3_random.py", base)
        run_script("Z3 + Tabular Q", "run_z3_tabular.py", base + [str(episodes)])

        for reward in ["cascade", "survival", "risk"]:
            run_script(f"Z3 + Approx Q ({reward})", "run_z3_approx.py", base + [str(episodes), "--reward", reward])

if __name__ == "__main__":
    main()