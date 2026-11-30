import pytest

from src.manager import Manager
from src.models import Parameters, Transfer


def test_tenants_settlements_sum_equals_apartment_costs():
    manager = Manager(Parameters())
    apartment_key, year, month = 'apart-polanka', 2025, 1

    apartment_costs = manager.get_apartment_costs(apartment_key, year, month)
    apartment_settlement = manager.get_settlement(apartment_key, year, month)
    tenants_settlements = manager.create_tenants_settlements(apartment_settlement)

    assert apartment_costs > 0
    assert len(tenants_settlements) > 0

    total_charged_pln = sum(ts.total_due_pln for ts in tenants_settlements)
    assert total_charged_pln == pytest.approx(apartment_costs)
    assert apartment_settlement.total_due_pln == pytest.approx(apartment_costs)


def test_get_debtors_returns_tenants_who_paid_less_than_rent():
    manager = Manager(Parameters())
    manager.transfers = [
        Transfer(amount_pln=1500.0, date='2025-02-03', settlement_year=2025, settlement_month=2, tenant='tenant-1'),
        Transfer(amount_pln=1000.0, date='2025-02-04', settlement_year=2025, settlement_month=2, tenant='tenant-2'),
        Transfer(amount_pln=300.0, date='2025-02-20', settlement_year=2025, settlement_month=2, tenant='tenant-2'),
        Transfer(amount_pln=5000.0, date='2025-01-05', settlement_year=2025, settlement_month=1, tenant='tenant-3'),
    ]

    debtors = manager.get_debtors('apart-polanka', month=2, year=2025)

    debtor_names = sorted(tenant.name for tenant in debtors)
    assert debtor_names == ['Adam Kowalski', 'Ewa Adamska']


def test_get_debtors_edge_cases():
    manager = Manager(Parameters())

    assert manager.get_debtors('apart-polanka', month=1, year=2025) == []
    assert manager.get_debtors('apartment-1', month=1, year=2025) is None
    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', month=13, year=2025)