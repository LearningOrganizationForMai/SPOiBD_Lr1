from datetime import timedelta
from django.core.exceptions import ValidationError
from booking.models import Reservation
from .common import BookingTestData


class ReservationModelTests(BookingTestData):
    def test_valid_reservation_is_saved(self):
        item = self.make_booking()

        self.assertEqual(Reservation.objects.count(), 1)
        self.assertEqual(Reservation.objects.get().pk, item.pk)

    def test_overlapping_reservation_is_rejected(self):
        self.make_booking()
        shift = timedelta(minutes=30)

        with self.assertRaisesMessage(ValidationError, "уже забронировано"):
            self.make_booking(start=self.start + shift, end=self.end + shift)

        self.assertEqual(Reservation.objects.count(), 1)

    def test_touching_intervals_are_allowed(self):
        self.make_booking()
        self.make_booking(start=self.end, end=self.end + timedelta(hours=1))

        self.assertEqual(Reservation.objects.count(), 2)
