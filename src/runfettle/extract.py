import re
from decimal import Decimal

REF = {
    "invoice": r"\bINVOICE\s+([A-Z]{1,5}-[0-9]{1,10})\b",
    "purchase_order": r"\bPURCHASE ORDER\s+([A-Z]{1,5}-[0-9]{1,10})\b",
    "receipt": r"\bGOODS RECEIPT\s+([A-Z]{1,5}-[0-9]{1,10})\b",
}
AMOUNT = re.compile(
    r"\b(USD|CAD|EUR|GBP)\s+([0-9]{1,9}|[0-9]{1,3}(?:,[0-9]{3}){1,2})(\.[0-9]{2})\b", re.I
)
COUNT = re.compile(r"\b(?:Ship|Received) ([0-9]{1,8})\b", re.I)


def document_fields(label, body):
    reference = re.search(REF[label], body, re.I)
    result = {"reference": reference.group(1).upper() if reference else None}
    if label == "invoice":
        values = {
            (currency.upper(), int(Decimal(amount.replace(",", "") + cents) * 100))
            for currency, amount, cents in AMOUNT.findall(body)
        }
        match = next(iter(values)) if len(values) == 1 else (None, None)
        result.update(currency=match[0], amount_minor=match[1], review_required=len(values) != 1)
    else:
        counts = {int(qty) for qty in COUNT.findall(body)}
        result.update(
            quantity=next(iter(counts)) if len(counts) == 1 else None,
            review_required=len(counts) != 1,
        )
    result["review_required"] |= reference is None
    return result
