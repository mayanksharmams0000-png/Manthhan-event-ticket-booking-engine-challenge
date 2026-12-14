import pytest

from src.exceptions import PaymentError
from src.models.booking import Booking, BookingStatus
from src.services.payment_methods import (
    CardPayment,
    NetBankingPayment,
    PaymentMethod,
    UPIPayment,
)


@pytest.mark.basic
@pytest.mark.baseline
def test_payment_method_is_abstract():
    with pytest.raises(TypeError):
        PaymentMethod()


@pytest.mark.basic
@pytest.mark.baseline
def test_all_methods_implement_the_common_interface():
    assert issubclass(CardPayment, PaymentMethod)
    assert issubclass(UPIPayment, PaymentMethod)
    assert issubclass(NetBankingPayment, PaymentMethod)


@pytest.mark.basic
@pytest.mark.baseline
def test_card_payment_success():
    result = CardPayment("4111111111111111", 12, 2030, "123").pay(100.0)
    assert result.success is True
    assert result.transaction_id


@pytest.mark.validation
@pytest.mark.baseline
def test_card_payment_rejects_invalid_number():
    with pytest.raises(PaymentError):
        CardPayment("1234", 12, 2030, "123").pay(100.0)


@pytest.mark.validation
@pytest.mark.baseline
def test_card_payment_rejects_expired_card():
    with pytest.raises(PaymentError):
        CardPayment("4111111111111111", 1, 2000, "123").pay(100.0)


@pytest.mark.basic
@pytest.mark.baseline
def test_card_payment_refund():
    card = CardPayment("4111111111111111", 12, 2030, "123")
    result = card.pay(100.0)
    assert card.refund(result.transaction_id) is True
    with pytest.raises(PaymentError):
        card.refund("")


@pytest.mark.business
def test_upi_payment_valid_vpa_succeeds():
    result = UPIPayment("alice@oksbi").pay(50.0)
    assert result.success is True
    assert result.transaction_id

    with pytest.raises(PaymentError):
        upi.refund("")


@pytest.mark.business
def test_upi_payment_rejects_invalid_vpa():
    with pytest.raises(PaymentError):
        UPIPayment("not-a-vpa").pay(50.0)


@pytest.mark.business
def test_upi_payment_refund():
    upi = UPIPayment("alice@oksbi")
    result = upi.pay(50.0)
    assert upi.refund(result.transaction_id) is True
    with pytest.raises(PaymentError):
        upi.refund("")


@pytest.mark.business
def test_netbanking_payment_valid_bank_succeeds():
    result = NetBankingPayment("HDFC").pay(75.0)
    assert result.success is True
    assert result.transaction_id
    


@pytest.mark.business
def test_netbanking_payment_rejects_unknown_bank():
    with pytest.raises(PaymentError):
        NetBankingPayment("FAKEBANK").pay(75.0)


@pytest.mark.business
def test_netbanking_payment_refund():
    netbanking = NetBankingPayment("HDFC")
    result = netbanking.pay(75.0)
    assert netbanking.refund(result.transaction_id) is True
    with pytest.raises(PaymentError):
        netbanking.refund("")


@pytest.mark.business
@pytest.mark.baseline
def test_payment_service_confirms_booking_via_method(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    store.add_booking(booking)

    card = CardPayment("4111111111111111", 12, 2030, "123")
    payment_service.process_payment(booking.id, 100.0, method=card)

    assert booking.status == BookingStatus.CONFIRMED

   
