import time

import pytest

from src.exceptions import InvalidStateError, NotFoundError, ValidationError
from src.models.booking import BookingStatus
from src.models.seat import SeatStatus


@pytest.mark.basic
@pytest.mark.baseline
def test_create_booking_basic(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    booking = booking_service.create_booking(reservation.id, "user-1")
    assert booking.status == BookingStatus.CONFIRMED
    assert booking.amount == published_event.price


@pytest.mark.state
@pytest.mark.baseline
def test_create_booking_moves_seat_to_booked(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    booking_service.create_booking(reservation.id, "user-1")
    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.BOOKED


@pytest.mark.business
def test_create_booking_from_expired_reservation_raises(
    reservation_service, booking_service, published_event
):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(
        published_event.id, seat_id, "user-1", ttl_seconds=0.01
    )
    time.sleep(0.05)
    reservation_service.expire_reservations()

    


@pytest.mark.business
def test_create_booking_from_cancelled_reservation_raises(
    reservation_service, booking_service, published_event
):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    reservation_service.cancel_reservation(reservation.id)

    


@pytest.mark.business
def test_create_booking_wrong_user_raises(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")

    


@pytest.mark.business
def test_create_booking_rolls_back_on_payment_failure(
    reservation_service, booking_service, published_event, monkeypatch
):
    from src.exceptions import PaymentError

    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")

    def fail(*args, **kwargs):
        raise PaymentError("card declined")

    monkeypatch.setattr(booking_service.payment_service, "process_payment", fail)

    

    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.RESERVED
    bookings = [b for b in reservation_service.store.bookings.values() if b.reservation_id == reservation.id]
    assert all(b.status != BookingStatus.CONFIRMED for b in bookings)


@pytest.mark.state
def test_cancel_booking_releases_seat(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    booking = booking_service.create_booking(reservation.id, "user-1")

    booking_service.cancel_booking(booking.id)

    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.AVAILABLE
    assert booking.status == BookingStatus.CANCELLED


@pytest.mark.state
def test_cancel_booking_twice_raises(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    booking = booking_service.create_booking(reservation.id, "user-1")
    booking_service.cancel_booking(booking.id)


@pytest.mark.basic
def test_get_booking_not_found_raises(booking_service):
    with pytest.raises(NotFoundError):
        booking_service.get_booking("no-such-booking")
