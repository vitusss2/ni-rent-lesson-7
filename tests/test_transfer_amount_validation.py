from src.manager import Manager
from src.models import Parameters, Transfer
import pytest

def make_transfer(amount_pln: float) -> Transfer:
    return Transfer(
        amount_pln=amount_pln,
        date="2025-01-15",
        settlement_year=2025,
        settlement_month=1,
        tenant="tenant-1",
    )


def test_transfer_amounts_report_only_out_of_range_records():
    manager = Manager(Parameters())
    excessive_refund = make_transfer(-500.01)
    excessive_payment = make_transfer(10_000.01)

    transfers = [
        excessive_refund,
        make_transfer(-500),
        make_transfer(-50),
        make_transfer(0),
        make_transfer(10_000),
        excessive_payment,
    ]
    manager.transfers = transfers.copy()

    errors = manager.validate_transfer_amounts(
        min_amount_pln=-500,
        max_amount_pln=10_000,
    )

    assert errors == [excessive_refund, excessive_payment]
    assert manager.transfers == transfers


def test_transfer_amounts_return_no_errors_for_empty_data():
    manager = Manager(Parameters())
    manager.transfers = []

    assert manager.validate_transfer_amounts(
        min_amount_pln=-500,
        max_amount_pln=10_000,
    ) == []

def test_transfer_amounts_reject_reversed_bounds():
    manager = Manager(Parameters())
    manager.transfers = []

    with pytest.raises(ValueError, match="Minimum transfer amount"):
        manager.validate_transfer_amounts(
            min_amount_pln=100,
            max_amount_pln=0,
        )
