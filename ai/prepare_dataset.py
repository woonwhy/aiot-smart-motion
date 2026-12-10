import csv
from common import ROOT, AXES, LABELS, WINDOW, parse

raw_dir = ROOT / "dataset" / "raw"
output = ROOT / "dataset" / "motion.csv"

rows = []
total = 0

for label in LABELS:
    for number in range(1, 6):
        session = f"{label}_{number}"
        path = raw_dir / f"{session}.jsonl"

        if not path.exists():
            raise SystemExit(f"Missing file: {path.name}")

        samples = []
        skipped = 0
        run = 0
        longest = 0
        previous = None

        with path.open() as f:
            for line in f:
                try:
                    seq, values = parse(line)

                    if previous is not None and seq == previous + 1:
                        run += 1
                    else:
                        run = 1

                    longest = max(longest, run)
                    previous = seq

                    samples.append([
                        session,
                        label,
                        seq,
                        *values.tolist()
                    ])

                except (ValueError, KeyError, TypeError):
                    skipped += 1

        if longest < WINDOW:
            raise SystemExit(
                f"Not enough continuous samples: {path.name}"
            )

        rows.extend(samples)
        total += len(samples)

        print(
            f"{session}: {len(samples)} samples, "
            f"{skipped} skipped"
        )

with output.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["session", "label", "seq", *AXES])
    writer.writerows(rows)

print("----------------------------")
print(f"Total samples: {total}")
print("Total sessions: 15")
print(f"Dataset saved: {output}")
print("Dataset ready for training")