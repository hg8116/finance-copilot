'''
1. Rs.450.00 debited from A/c XX1234 on 21-11-26 to VPA swiggy@icici (UPI Ref 633512345678). Avl Bal Rs.18,240.55 - Bank A

2. Your A/c XXXXXX5678 is credited with INR 85,000.00 on 01-Nov-2026 by NEFT from ACME TECH PVT LTD. Available balance: INR 1,02,340.20 - Bank B

3. Txn of INR 2,499.00 done on Bank C Credit Card XX9012 at AMAZON PAY INDIA on 15/11/2026 14:32. Avl limit: INR 47,501.00

4. Rs 10,000 withdrawn at ATM S1BW000123 from A/c **3456 on 18NOV26. Bal: Rs 34,560.75 - Bank D

5. Refund of Rs.799.00 from MYNTRA credited to your A/c XX1234 on 20-11-26. Avl Bal Rs.19,039.55 - Bank A

6. Your UPI txn of Rs.1,200.00 to ZOMATO on 22-11-26 has FAILED. Amount, if debited, will be reversed within 48 hrs - Bank A

7. EMI of Rs.12,345 for Loan A/c XX7788 has been auto-debited from A/c XX5678 on 05-11-2026 - Bank B

8. Payment of Rs.15,620.00 received towards your Bank C Credit Card XX9012 on 10/11/2026. Thank you!

9. 482913 is your OTP for txn of Rs.3,999.00 at FLIPKART. Valid for 5 mins. Do not share with anyone - Bank C

10. Get a Pre-approved Personal Loan of up to Rs.5,00,000 at 10.5% p.a.! Apply now: bit.ly/xxxx - Bank B
'''

import random
from datetime import date, timedelta
from decimal import Decimal

from finance_copilot.models.transactions import (
    AccountType,
    Category,
    Channel,
    Direction,
    MessageType,
    TransactionRecord,
)

BANKS = ["Bank A", "Bank B", "Bank C", "Bank D"]
CURRENCIES = ["Rs.", "Rs ", "INR "]

# (name, category, vpa)
UPI_MERCHANTS = [
    ("Swiggy", Category.FOOD, "swiggy@icici"),
    ("Zomato", Category.FOOD, "zomato@hdfcbank"),
    ("BigBasket", Category.GROCERIES, "bigbasket@axl"),
    ("Blinkit", Category.GROCERIES, "blinkit@ybl"),
    ("Uber", Category.TRAVEL, "uber@paytm"),
    ("Jio", Category.BILLS, "jio@ybl"),
]

EMPLOYERS = [
    "Acme Tech Pvt Ltd",
    "Globex Solutions Pvt Ltd",
    "Initech Software Ltd",
]


def indian_grouping(amount: Decimal, decimals: bool = True) -> str:
    """Format with Indian digit grouping: 102340.2 -> '1,02,340.20' ('1,02,340' without decimals)."""
    whole, frac = f"{amount:.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    return f"{whole}.{frac}" if decimals else whole


def random_amount(rng: random.Random, low: int, high: int) -> Decimal:
    return (Decimal(rng.randrange(low * 100, high * 100)) / 100).quantize(Decimal("0.01"))


def random_digits(rng: random.Random, n: int) -> str:
    return "".join(rng.choices("0123456789", k=n))


def upi_debit(rng: random.Random, today: date | None = None) -> TransactionRecord:
    """Template 1: Rs.450.00 debited from A/c XX1234 on 21-11-26 to VPA swiggy@icici (UPI Ref ...). Avl Bal ... - Bank A"""
    today = today or date.today()
    _name, category, vpa = rng.choice(UPI_MERCHANTS)  # the text shows only the VPA, not the name
    currency = rng.choice(CURRENCIES)
    amount = random_amount(rng, 50, 3000)
    balance = random_amount(rng, 500, 200_000)
    txn_date = today - timedelta(days=rng.randint(0, 89))
    last4 = random_digits(rng, 4)
    ref = random_digits(rng, 12)
    bank = rng.choice(BANKS)

    text = (
        f"{currency}{indian_grouping(amount)} debited from A/c XX{last4} "
        f"on {txn_date:%d-%m-%y} to VPA {vpa} (UPI Ref {ref}). "
        f"Avl Bal {currency}{indian_grouping(balance)} - {bank}"
    )
    return TransactionRecord(
        message_type=MessageType.TRANSACTION,
        account_last4=last4,
        account_type=AccountType.BANK_ACCOUNT,
        direction=Direction.DEBIT,
        amount=amount,
        transaction_date=txn_date,
        channel=Channel.UPI,
        category=category,
        merchant_name=vpa.split("@")[0],  # the text shows only the VPA, so use its handle
        merchant_vpa=vpa,
        reference_id=ref,
        balance=balance,
        raw_message=text,
    )


def neft_salary(rng: random.Random, today: date | None = None) -> TransactionRecord:
    """Template 2: Your A/c XXXXXX5678 is credited with INR 85,000.00 on 01-Nov-2026 by NEFT from ACME TECH PVT LTD. Available balance: ... - Bank B"""
    today = today or date.today()
    employer = rng.choice(EMPLOYERS).upper()  # exactly as written in the text
    currency = rng.choice(CURRENCIES)
    amount = random_amount(rng, 25_000, 250_000)
    balance = random_amount(rng, 500, 500_000)
    # Salary lands on the 1st of a recent month.
    txn_date = (today - timedelta(days=rng.randint(0, 60))).replace(day=1)
    last4 = random_digits(rng, 4)
    bank = rng.choice(BANKS)

    text = (
        f"Your A/c XXXXXX{last4} is credited with {currency}{indian_grouping(amount)} "
        f"on {txn_date:%d-%b-%Y} by NEFT from {employer}. "
        f"Available balance: {currency}{indian_grouping(balance)} - {bank}"
    )
    return TransactionRecord(
        message_type=MessageType.TRANSACTION,
        account_last4=last4,
        account_type=AccountType.BANK_ACCOUNT,
        direction=Direction.CREDIT,
        amount=amount,
        transaction_date=txn_date,
        channel=Channel.NEFT,
        category=Category.SALARY,
        merchant_name=employer,
        balance=balance,
        raw_message=text,
    )


OTP_MERCHANTS = ["Flipkart", "Amazon", "Myntra", "MakeMyTrip", "Netflix", "Swiggy"]


def failed_upi(rng: random.Random, today: date | None = None) -> TransactionRecord:
    """Template 6: Your UPI txn of Rs.1,200.00 to ZOMATO on 22-11-26 has FAILED. Amount, if debited, will be reversed within 48 hrs - Bank A"""
    today = today or date.today()
    name = rng.choice(UPI_MERCHANTS)[0].upper()  # exactly as written in the text
    currency = rng.choice(CURRENCIES)
    amount = random_amount(rng, 50, 3000)
    txn_date = today - timedelta(days=rng.randint(0, 89))
    reversal = rng.choice(["48 hrs", "3-5 working days"])
    bank = rng.choice(BANKS)

    text = (
        f"Your UPI txn of {currency}{indian_grouping(amount)} to {name} "
        f"on {txn_date:%d-%m-%y} has FAILED. "
        f"Amount, if debited, will be reversed within {reversal} - {bank}"
    )
    # The text does not say which account or whether money left, so those stay empty.
    return TransactionRecord(
        message_type=MessageType.FAILED_TRANSACTION,
        amount=amount,
        transaction_date=txn_date,
        channel=Channel.UPI,
        merchant_name=name,
        raw_message=text,
    )


def otp_message(rng: random.Random, today: date | None = None) -> TransactionRecord:
    """Template 9: 482913 is your OTP for txn of Rs.3,999.00 at FLIPKART. Valid for 5 mins. Do not share with anyone - Bank C"""
    merchant = rng.choice(OTP_MERCHANTS).upper()
    currency = rng.choice(CURRENCIES)
    amount = random_amount(rng, 100, 10_000)
    otp = random_digits(rng, 6)
    minutes = rng.choice([3, 5, 10])
    bank = rng.choice(BANKS)

    text = (
        f"{otp} is your OTP for txn of {currency}{indian_grouping(amount)} at {merchant}. "
        f"Valid for {minutes} mins. Do not share with anyone - {bank}"
    )
    # The amount and merchant are in the text, but an OTP is not a transaction,
    # so only the message type is labeled.
    return TransactionRecord(message_type=MessageType.OTP, raw_message=text)


def promotion(rng: random.Random, today: date | None = None) -> TransactionRecord:
    """Template 10: Get a Pre-approved Personal Loan of up to Rs.5,00,000 at 10.5% p.a.! Apply now: bit.ly/xxxx - Bank B"""
    currency = rng.choice(CURRENCIES)
    amount = Decimal(rng.randrange(50_000, 1_500_001, 50_000))
    rate = f"{rng.uniform(9.5, 16):.1f}"
    link = "bit.ly/" + "".join(rng.choices("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", k=6))
    bank = rng.choice(BANKS)

    text = (
        f"Get a Pre-approved Personal Loan of up to {currency}{indian_grouping(amount, decimals=False)} "
        f"at {rate}% p.a.! Apply now: {link} - {bank}"
    )
    return TransactionRecord(message_type=MessageType.PROMOTION, raw_message=text)
