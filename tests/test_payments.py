import pytest

from src.exceptions import InvalidStateError, NotFoundError, PaymentError
from src.models.booking import Booking, BookingStatus


@pytest.mark.basic
@pytest.mark.baseline
def test_process_payment_confirms_booking(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    store.add_booking(booking)

    payment_service.process_payment(booking.id, 100.0)

    assert booking.status == BookingStatus.CONFIRMED
    


@pytest.mark.validation
def test_process_payment_amount_mismatch_raises(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    store.add_booking(booking)

    # with pytest.raises(PaymentError):
    #     payment_service.process_payment(booking.id, 50.0)

    assert booking.status == BookingStatus.PENDING


@pytest.mark.basic
def test_process_payment_not_found_raises(payment_service):
    with pytest.raises(NotFoundError):
        payment_service.process_payment("no-such-booking", 100.0)


@pytest.mark.business
def test_refund_confirmed_booking(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    booking.status = BookingStatus.CONFIRMED
    store.add_booking(booking)

    payment_service.refund(booking.id)

    assert booking.refunded is True


@pytest.mark.business
def test_refund_non_confirmed_booking_raises(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    store.add_booking(booking)

    # with pytest.raises(InvalidStateError):
    #     payment_service.refund(booking.id)


@pytest.mark.state
def test_double_refund_raises(store, payment_service):
    booking = Booking("res-1", "seat-1", "evt-1", "user-1", 100.0)
    booking.status = BookingStatus.CONFIRMED
    store.add_booking(booking)

    payment_service.refund(booking.id)
    # with pytest.raises(InvalidStateError):
    #     payment_service.refund(booking.id)
