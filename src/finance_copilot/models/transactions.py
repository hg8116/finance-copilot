from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4
from enum import Enum

from pydantic import BaseModel, Field, model_validator

class MessageType(str, Enum):
    TRANSACTION = "transaction"
    FAILED_TRANSACTION = "failed_transaction"
    OTP = "otp"
    PROMOTION = "promotion"
    OTHER = "other"


class AccountType(str, Enum):
    BANK_ACCOUNT = "bank_account"
    CREDIT_CARD = "credit_card"
    LOAN = "loan"


class Direction(str, Enum):
    DEBIT = "debit"
    CREDIT = "credit"


class Channel(str, Enum):
    UPI = "upi"
    CARD = "card"
    NEFT = "neft"
    IMPS = "imps"
    ATM = "atm"
    AUTO_DEBIT = "auto_debit"
    OTHER = "other"


class Category(str, Enum):
    FOOD = "food"
    SHOPPING = "shopping"
    GROCERIES = "groceries"
    TRAVEL = "travel"
    BILLS = "bills"
    RENT = "rent"
    SALARY = "salary"
    EMI = "emi"
    ATM_CASH = "atm_cash"
    TRANSFER = "transfer"
    REFUND = "refund"
    OTHER = "other"
    CREDIT_CARD_PAYMENT = "credit_card_payment"



class ParsedMessage(BaseModel):
    message_type: MessageType = Field(
        description=(
            "transaction: money actually moved. "
            "failed_transaction: the message says the payment failed or will be reversed. "
            "otp: contains a one-time password, even if it mentions an amount or merchant. "
            "promotion: an offer or advertisement, even if it mentions an amount. "
            "other: none of the above, e.g. a balance alert or payment due reminder."
        )
    )

    account_last4: str | None = Field(
        default=None,
        pattern=r"^\d{4}$",
        description=(
            "Last four digits of the user's own account or card, not the other party's. "
            "Example: 'A/c XX1234' gives '1234'."
        )
    )

    account_type: AccountType | None = Field(
        default=None,
        description=(
            "bank_account: savings or current account, including debit card spends. "
            "credit_card: spend, refund or payment on a credit card. "
            "loan: a loan account, e.g. a disbursal or a repayment credited to the loan."
        )
    )

    direction: Direction | None = Field(
        default=None,
        description=(
            "Seen from the account in account_type. "
            "debit: money out or a card spend, e.g. 'Rs.450 debited' or 'spent on your card'. "
            "credit: money in, e.g. a salary, a refund, or a payment received on a credit card."
        )
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        decimal_places=2,
        description=(
            "Amount of this transaction as a positive number, without currency symbol or commas. "
            "Not the balance or credit limit. Example: 'Rs.1,250.00 debited' gives 1250.00."
        )
    )

    transaction_date: date | None = Field(
        default=None,
        description=(
            "Date the transaction occurred, as YYYY-MM-DD. Indian bank messages usually use "
            "day-month-year. Example: '21-11-26' gives 2026-11-21."
        )
    )

    channel: Channel | None = Field(
        default=None,
        description=(
            "upi: UPI payment, often showing a VPA or UPI reference. "
            "card: debit or credit card purchase, in a shop or online. "
            "neft: NEFT transfer. imps: IMPS transfer. "
            "atm: cash withdrawal or deposit at an ATM. "
            "auto_debit: automatic collection, e.g. a NACH or e-mandate EMI or subscription. "
            "other: any other channel, e.g. RTGS, cheque or net banking."
        )
    )

    category: Category | None = Field(
        default=None,
        description=(
            "food: restaurants and food delivery, e.g. Swiggy. "
            "shopping: retail purchases, e.g. Amazon or Myntra. "
            "groceries: supermarkets and grocery delivery, e.g. BigBasket or Blinkit. "
            "travel: cabs, trains, flights, hotels or fuel, e.g. Uber or IRCTC. "
            "bills: utilities, recharges and subscriptions, e.g. electricity or mobile. "
            "rent: rent paid to a landlord. salary: salary received. "
            "emi: loan or EMI instalment. atm_cash: cash withdrawn from an ATM. "
            "transfer: money sent to or received from a person or the user's own account. "
            "refund: money returned for an earlier payment, including reversals. "
            "credit_card_payment: paying a credit card bill, not a purchase made with the card. "
            "other: none of the above."
        )
    )

    merchant_name: str | None = Field(
        default=None,
        description=(
            "Merchant, person or beneficiary on the other side of the transaction, not the user's "
            "bank. Example: 'Swiggy'. Null if the message does not identify one."
        )
    )

    merchant_vpa: str | None = Field(
        default=None,
        description=(
            "UPI Virtual Payment Address of the other party, not the user's own. "
            "Example: 'swiggy@icici'. Null if the message does not show one."
        )
    )

    reference_id: str | None = Field(
        default=None,
        description=(
            "Reference that identifies this transaction, such as a UTR, UPI Ref or transaction ID, "
            "copied exactly. Example: 'UPI Ref 633512345678' gives '633512345678'."
        )
    )

    balance: Decimal | None = Field(
        default=None,
        description=(
            "Account balance after the transaction, only if the message states it. Do not calculate "
            "it, and do not use a credit card's available limit. "
            "Example: 'Avl Bal Rs.18,240.55' gives 18240.55."
        )
    )

    @model_validator(mode="after")
    def validate_transaction_fields(self):
        if self.message_type == MessageType.TRANSACTION:
            required_fields = [
                "account_type",
                "direction",
                "amount",
                "transaction_date",
                "channel",
                "category",
            ]

            missing = [
                field
                for field in required_fields
                if getattr(self, field) is None
            ]

            if missing:
                raise ValueError(
                    f"Required for transaction: {', '.join(missing)}"
                )

        return self


class TransactionRecord(ParsedMessage):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field (
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp when the record was created."
    )
    raw_message: str = Field(
        description="Original, unprocessed message received from the user."
    )
     

if __name__ == "__main__":
    txn = TransactionRecord(
        message_type="transaction",
        account_type="bank_account",
        direction="debit",
        amount="500.50",
        transaction_date="2026-11-28",
        channel="upi",
        category="food",
        merchant_name="Swiggy",
        raw_message="1. Rs.450.00 debited from A/c XX1234 on 21-11-26 to VPA swiggy@icici (UPI Ref 633512345678). Avl Bal Rs.18,240.55 - Bank A"
    )

    print(txn.model_dump_json(indent=2))
