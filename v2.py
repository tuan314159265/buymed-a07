# Payment calculator v2 (Bai 3)
import json
import sys


def is_valid_int(v) -> bool:
    return type(v) is int and 0 <= v <= 1_000_000_000


def solve(x):
    if not isinstance(x, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    order_id = x.get("id")
    sub = x.get("subtotal")
    ship = x.get("shipping")
    eligible = x.get("eligible")

    if not (
        is_valid_int(sub)
        and is_valid_int(ship)
        and is_valid_int(eligible)
        and eligible <= sub
    ):
        return {"id": order_id, "error": "INVALID_INPUT"}

    automatic_discount = min(eligible // 10, 100_000) if eligible > 540_000 else 0
    voucher_discount = 0
    final_shipping = 0 if sub >= 1_110_000 else ship
    total = sub - automatic_discount - voucher_discount + final_shipping

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": final_shipping,
        "total": total,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)
    print(json.dumps([solve(x) for x in rows]))
