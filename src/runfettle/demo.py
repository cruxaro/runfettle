from .contracts import dump

LIVE_OBJECTS = (
    (
        "DOC-216",
        "document",
        "June supplier invoice",
        "INVOICE IV-4217. Amount due USD 1,260.50. Net 30.",
    ),
    (
        "SIG-533",
        "investigation",
        "South dock variance",
        "Physical count is 52 seal assemblies, but inventory shows 80.",
    ),
    (
        "TCK-304",
        "ticket",
        "Damaged delivery",
        "Parcel arrived cracked. Please route this shipping complaint.",
    ),
    (
        "TCK-305",
        "ticket",
        "Account reactivation",
        "The account remains closed after the password was reset.",
    ),
)


def seed(conn):
    conn.executemany(
        "INSERT OR IGNORE INTO objects VALUES (?,?,?,?,1,NULL,?)",
        [(key, kind, title, body, facts_for(key)) for key, kind, title, body in LIVE_OBJECTS],
    )


VALIDATION_OBJECTS = {
    "document": (
        (
            "H-D11",
            "August from Lakeshore",
            "INVOICE B-102. Pay USD 890.25 within 30 days.",
            "invoice",
        ),
        (
            "H-D12",
            "Order approval",
            "PURCHASE ORDER EQ-981. Ship 75 rail clips to bay 8.",
            "purchase_order",
        ),
        (
            "H-D13",
            "Unload confirmation",
            "GOODS RECEIPT RN-91. Received 25 cartons at 08:30.",
            "receipt",
        ),
        (
            "H-D14",
            "Invoice for carrier",
            "INVOICE ZA-81. CAD 760.45 is payable on receipt.",
            "invoice",
        ),
        (
            "H-D15",
            "Authorized procurement",
            "PURCHASE ORDER VM-24. Ship 200 sleeves before September.",
            "purchase_order",
        ),
        (
            "H-D16",
            "Gate sheet",
            "GOODS RECEIPT RV-812. Received 12 straps and the supervisor signed.",
            "receipt",
        ),
    ),
    "investigation": (
        (
            "H-I11",
            "PO revised",
            "Everett moved today's planned dispatch to Thursday, four days late.",
            "supplier_delay",
        ),
        (
            "H-I12",
            "Rack A discrepancy",
            "WMS shows 260 units of MX. A second physical count showed 224.",
            "stock_variance",
        ),
        (
            "H-I13",
            "Shift review",
            "Shipments are on schedule and the counts match the ledger close.",
            "healthy",
        ),
        (
            "H-I14",
            "Missed dock booking",
            "Supplier transportation missed the confirmed due date and is two days behind.",
            "supplier_delay",
        ),
        (
            "H-I15",
            "Count report",
            "Inventory recount found 42 rods while the system expects 64 rods.",
            "stock_variance",
        ),
        (
            "H-I16",
            "Control run",
            "Book quantity equals the count. Vendor dispatch hit its scheduled time.",
            "healthy",
        ),
    ),
    "ticket": (
        (
            "H-T11",
            "Wrong total",
            "My card was billed twice for the same order. Please send a refund.",
            "billing",
        ),
        (
            "H-T12",
            "Order in transit",
            "The carrier has not delivered the pallet. Can you share tracking?",
            "fulfillment",
        ),
        (
            "H-T13",
            "Password reset loop",
            "I cannot log in after resetting my password twice.",
            "access",
        ),
        (
            "H-T14",
            "Missing refund",
            "The bank has not received the credit for invoice A-24.",
            "billing",
        ),
        (
            "H-T15",
            "Parcel at wrong depot",
            "Can the carrier reroute the box to my correct delivery address?",
            "fulfillment",
        ),
        (
            "H-T16",
            "Account link",
            "The account invitation expired and I cannot sign into the account.",
            "access",
        ),
    ),
}


METRICS = {
    "SIG-533": (80, 52, 0),
    "H-I11": (30, 30, 96),
    "H-I12": (260, 224, 0),
    "H-I13": (80, 80, 0),
    "H-I14": (20, 20, 48),
    "H-I15": (64, 42, 0),
    "H-I16": (42, 42, 0),
}


def facts_for(key):
    if key not in METRICS:
        return None
    keys = ("book_units", "counted_units", "supplier_late_hours")
    return dump(dict(zip(keys, METRICS[key], strict=True)))
