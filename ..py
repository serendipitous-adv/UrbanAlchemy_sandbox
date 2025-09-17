import json
from pathlib import Path

# Paths to the two JSON files
file_a = Path("deployment_records/deployment_record.json")
file_b = Path("features/blockchain/deployment_record.json")


def load_json(path: Path):
    if not path.exists():
        print(f"[ERROR] File not found: {path}")
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def compare_json(json_a, json_b):
    if json_a == json_b:
        print("[OK] Files are identical.")
        return True

    print("[WARNING] Files differ!")

    # Optional: list keys that differ
    keys_a = set(json_a.keys())
    keys_b = set(json_b.keys())

    added = keys_b - keys_a
    removed = keys_a - keys_b
    common = keys_a & keys_b

    if added:
        print(f"  Keys only in {file_b}: {added}")
    if removed:
        print(f"  Keys only in {file_a}: {removed}")

    # Check differences in common keys
    for key in common:
        if json_a[key] != json_b[key]:
            print(f"  Value differs for key '{key}': {json_a[key]} != {json_b[key]}")

    return False


def main():
    json_a = load_json(file_a)
    json_b = load_json(file_b)

    if json_a is None or json_b is None:
        return

    compare_json(json_a, json_b)


if __name__ == "__main__":
    main()
