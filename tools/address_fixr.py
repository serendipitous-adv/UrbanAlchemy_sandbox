import json
import os

# Path to your deployment record
DEPLOYMENT_FILE = "../deployment_records/deployment_record.json"


def load_deployment_record(path):
    if not os.path.exists(path):
        print(f"No deployment record found at {path}. Creating a new one.")
        return {}
    with open(path, "r") as f:
        return json.load(f)


def save_deployment_record(record, path):
    with open(path, "w") as f:
        json.dump(record, f, indent=2)
    print(f"✅ Deployment record saved to {path}")


def verify_addresses(record):
    updated = False
    for contract_name, info in record.items():
        address = info.get("address")
        if not address:
            print(f"⚠️  Contract '{contract_name}' is missing an address.")
            new_address = input(f"Enter the deployed address for '{contract_name}': ").strip()
            if new_address:
                info["address"] = new_address
                updated = True
    return updated


def main():
    record = load_deployment_record(DEPLOYMENT_FILE)

    if not record:
        print("Deployment record is empty. You may need to add contract entries manually.")
        contract_name = input("Enter a contract name to add: ").strip()
        address = input(f"Enter the deployed address for '{contract_name}': ").strip()
        record[contract_name] = {"address": address, "abi": []}  # Add ABI later
        save_deployment_record(record, DEPLOYMENT_FILE)
        return

    if verify_addresses(record):
        save_deployment_record(record, DEPLOYMENT_FILE)
    else:
        print("All contracts have addresses ✅")


if __name__ == "__main__":
    main()
