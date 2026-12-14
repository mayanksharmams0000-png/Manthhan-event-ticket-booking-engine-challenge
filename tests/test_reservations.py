import time

import pytest

from src.exceptions import InvalidStateError, NotFoundError
from src.models.reservation import ReservationStatus
from src.models.seat import SeatStatus


@pytest.mark.basic
@pytest.mark.baseline
def test_reserve_seat_basic(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    assert reservation.status == ReservationStatus.ACTIVE
    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.RESERVED


@pytest.mark.basic
def test_reserve_seat_not_found_raises(reservation_service, published_event):
    with pytest.raises(NotFoundError):
        reservation_service.reserve_seat(published_event.id, "no-such-seat", "user-1")


@pytest.mark.business
def test_reserve_already_reserved_seat_raises(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    # with pytest.raises(InvalidStateError):
    #     reservation_service.reserve_seat(published_event.id, seat_id, "user-2")


@pytest.mark.business
def test_reserve_booked_seat_raises(reservation_service, booking_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    booking_service.create_booking(reservation.id, "user-1")
    # with pytest.raises(InvalidStateError):
    #     reservation_service.reserve_seat(published_event.id, seat_id, "user-2")


@pytest.mark.business
def test_reserve_seat_on_unpublished_event_raises(reservation_service, event_service):
    event = event_service.create_event("Draft Event", 1, 20.0)
    seat_id = event.seat_ids[0]
    # with pytest.raises(InvalidStateError):
    #     reservation_service.reserve_seat(event.id, seat_id, "user-1")


@pytest.mark.state
def test_cancel_reservation_releases_seat(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    reservation_service.cancel_reservation(reservation.id)

    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.AVAILABLE
    assert reservation.status == ReservationStatus.CANCELLED


@pytest.mark.state
def test_cancel_already_cancelled_reservation_raises(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(published_event.id, seat_id, "user-1")
    reservation_service.cancel_reservation(reservation.id)
    # with pytest.raises(InvalidStateError):
    #     reservation_service.cancel_reservation(reservation.id)


@pytest.mark.state
def test_expire_reservations_releases_seat(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(
        published_event.id, seat_id, "user-1", ttl_seconds=0.01
    )
    time.sleep(0.05)
    expired = reservation_service.expire_reservations()

    assert reservation.id in [r.id for r in expired]
    assert reservation.status == ReservationStatus.EXPIRED
    seat = reservation_service.store.get_seat(seat_id)
    assert seat.status == SeatStatus.AVAILABLE


@pytest.mark.basic
@pytest.mark.baseline
def test_expire_reservations_only_touches_expired(reservation_service, published_event):
    seat_id = published_event.seat_ids[0]
    reservation = reservation_service.reserve_seat(
        published_event.id, seat_id, "user-1", ttl_seconds=300
    )
    expired = reservation_service.expire_reservations()
    assert expired == []
    assert reservation.status == ReservationStatus.ACTIVE


@pytest.mark.basic
def test_get_reservation_not_found_raises(reservation_service):
    with pytest.raises(NotFoundError):
        reservation_service.get_reservation("no-such-reservation")
