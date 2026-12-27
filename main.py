"""Blood bank inventory and issue tracking on a blockchain.

Run:  python main.py
"""

import argparse
import hashlib
import json
import time

DIFFICULTY = 2
BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


class Block:
    def __init__(self, index, data, prev_hash, nonce=0, timestamp=None):
        self.index, self.data, self.prev_hash, self.nonce = index, data, prev_hash, nonce
        self.timestamp = time.time() if timestamp is None else timestamp
        self.hash = self.compute_hash()

    def compute_hash(self):
        payload = json.dumps({
            "index": self.index, "timestamp": round(self.timestamp, 4), "data": self.data,
            "prev_hash": self.prev_hash, "nonce": self.nonce,
        }, sort_keys=True)
        return hashlib.sha256(payload.encode()).hexdigest()


class BloodBankChain:
    def __init__(self, difficulty=DIFFICULTY):
        self.difficulty = difficulty
        self.chain = [Block(0, {"type": "genesis"}, "0" * 64, timestamp=0.0)]
        self.units = {}

    def _mine(self, data):
        nonce = 0
        while True:
            block = Block(len(self.chain), data, self.chain[-1].hash, nonce)
            if block.hash.startswith("0" * self.difficulty):
                self.chain.append(block)
                return block
            nonce += 1

    def register_unit(self, unit_id, donor, blood_group, city, collected_on):
        if blood_group not in BLOOD_GROUPS:
            raise ValueError("Unknown blood group")
        if unit_id in self.units:
            raise ValueError(f"Unit {unit_id} already registered")
        self.units[unit_id] = {"unit_id": unit_id, "donor": donor, "blood_group": blood_group,
                               "city": city, "collected_on": collected_on, "status": "available"}
        return self._mine({"type": "register", "unit_id": unit_id, "donor": donor,
                           "blood_group": blood_group, "city": city, "collected_on": collected_on})

    def issue(self, unit_id, hospital, patient_ref):
        unit = self.units.get(unit_id)
        if unit is None:
            raise ValueError(f"Unknown unit {unit_id}")
        if unit["status"] != "available":
            raise ValueError(f"Unit {unit_id} is {unit['status']}, not available")
        unit["status"] = "issued"
        return self._mine({"type": "issue", "unit_id": unit_id, "hospital": hospital,
                           "patient_ref": patient_ref})

    def discard(self, unit_id, reason):
        unit = self.units.get(unit_id)
        if unit is None:
            raise ValueError(f"Unknown unit {unit_id}")
        if unit["status"] != "available":
            raise ValueError(f"Unit {unit_id} is {unit['status']}, cannot discard")
        unit["status"] = "discarded"
        return self._mine({"type": "discard", "unit_id": unit_id, "reason": reason})

    def inventory(self):
        counts = {g: 0 for g in BLOOD_GROUPS}
        for unit in self.units.values():
            if unit["status"] == "available":
                counts[unit["blood_group"]] += 1
        return counts

    def is_valid(self):
        for i in range(1, len(self.chain)):
            cur, prev = self.chain[i], self.chain[i - 1]
            if cur.hash != cur.compute_hash() or cur.prev_hash != prev.hash:
                return False
        return True


def main():
    parser = argparse.ArgumentParser(description="Blockchain blood bank")
    parser.parse_args()

    bank = BloodBankChain()
    units = [
        ("BB-1001", "Rohan Mehta", "O+", "Jaipur", "2026-12-20"),
        ("BB-1002", "Sana Khan", "O+", "Jaipur", "2026-12-21"),
        ("BB-1003", "Aarav Verma", "A+", "Ajmer", "2026-12-22"),
        ("BB-1004", "Neha Rao", "B+", "Jaipur", "2026-12-23"),
        ("BB-1005", "Imran Ali", "AB-", "Kota", "2026-12-24"),
    ]
    for unit in units:
        bank.register_unit(*unit)
    bank.issue("BB-1001", "SMS Hospital", "PAT-7781")

    print("Available inventory:", {k: v for k, v in bank.inventory().items() if v})
    for action in [lambda: bank.issue("BB-1001", "Other Hospital", "PAT-0002"),
                   lambda: bank.register_unit("BB-1001", "X", "O+", "Jaipur", "2026-12-25"),
                   lambda: bank.register_unit("BB-2000", "X", "Z-", "Jaipur", "2026-12-25")]:
        try:
            action()
        except ValueError as exc:
            print("Rejected:", exc)

    print(f"Blocks: {len(bank.chain)}   chain valid: {bank.is_valid()}")
    bank.chain[2].data["blood_group"] = "A-"
    print("Chain valid after tampering:", bank.is_valid())


if __name__ == "__main__":
    main()
