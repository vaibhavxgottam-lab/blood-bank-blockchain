# Blood Bank Blockchain

Tracks donated blood units, their issue to hospitals and the live inventory on a blockchain.

## Highlights

- Registers each unit with donor, blood group, city and collection date.
- Issues units to hospitals and blocks double-issue, unknown units and duplicate IDs.
- Live inventory per blood group.
- Hash-link checks detect tampering with records.

## Run

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python main.py
```

Standard library only.

## How it works

`BloodBankChain.register_unit()` validates the blood group and creates an available unit. `issue()` and `discard()` change status only when the unit is available and mine a block for each change. `inventory()` counts available units per group. The demo registers five units, issues one, prints inventory, tests three rejected operations and a tamper case.

For a hospital network, add expiry alerts, donor screening privacy and multi-node consensus.

## Structure

```
main.py     blocks, inventory logic, validation, demo
requirements.txt
```

## License

MIT
