from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from booking.models import Reservation
from .common import BookingTestData


class ReservationViewTests(BookingTestData):
    def setUp(self):
        self.client.force_login(self.owner)

    def post_booking(self, url, start, end, purpose="Защита ЛР"):
        return self.client.post(url, {
            "equipment": self.projector.pk,
            "start": timezone.localtime(start).strftime("%Y-%m-%dT%H:%M"),
            "end": timezone.localtime(end).strftime("%Y-%m-%dT%H:%M"),
            "purpose": purpose,
        })

    def test_owner_can_open_edit_form(self):
        item = self.make_booking()

        response = self.client.get(reverse("reservation_edit", args=[item.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].instance.pk, item.pk)

    def test_other_user_cannot_open_edit_form(self):
        item = self.make_booking()
        self.client.force_login(self.other)

        response = self.client.get(reverse("reservation_edit", args=[item.pk]))

        self.assertEqual(response.status_code, 404)

    def test_create_reservation_from_post(self):
        response = self.post_booking(
            reverse("reservation_create"), self.start, self.end
        )

        self.assertRedirects(response, reverse("reservation_list"))
        item = Reservation.objects.get()
        self.assertEqual(item.user, self.owner)
        self.assertEqual(item.equipment, self.projector)
        self.assertEqual(item.purpose, "Защита ЛР")

    def test_owner_can_edit_reservation(self):
        item = self.make_booking()

        response = self.post_booking(
            reverse("reservation_edit", args=[item.pk]),
            self.start, self.end, purpose="Обновлённая цель",
        )

        self.assertRedirects(response, reverse("reservation_list"))
        item.refresh_from_db()
        self.assertEqual(item.purpose, "Обновлённая цель")
        self.assertEqual(Reservation.objects.count(), 1)

    def test_cancel_own_reservation_preserves_history(self):
        item = self.make_booking()

        response = self.client.post(reverse("reservation_cancel", args=[item.pk]))

        self.assertRedirects(response, reverse("reservation_list"))
        item.refresh_from_db()
        self.assertFalse(item.confirmed)
        self.assertEqual(Reservation.objects.count(), 1)

    def test_cancelled_slot_can_be_booked_again(self):
        item = self.make_booking()
        self.client.post(reverse("reservation_cancel", args=[item.pk]))

        response = self.post_booking(
            reverse("reservation_create"), self.start, self.end
        )

        self.assertRedirects(response, reverse("reservation_list"))
        item.refresh_from_db()
        self.assertFalse(item.confirmed)
        new_item = Reservation.objects.get(confirmed=True)
        self.assertNotEqual(new_item.pk, item.pk)
        self.assertEqual((new_item.start, new_item.end), (item.start, item.end))

    def test_other_user_cannot_cancel_reservation(self):
        item = self.make_booking()
        self.client.force_login(self.other)

        response = self.client.post(reverse("reservation_cancel", args=[item.pk]))

        self.assertEqual(response.status_code, 404)
        item.refresh_from_db()
        self.assertTrue(item.confirmed)

    def test_zero_length_interval_is_rejected(self):
        response = self.post_booking(
            reverse("reservation_create"), self.start, self.start
        )

        self.assertContains(response, "Окончание должно быть позже начала.")
        self.assertFalse(Reservation.objects.exists())

    def test_conflict_does_not_create_second_reservation(self):
        self.make_booking(user=self.other)
        shift = timedelta(minutes=30)

        response = self.post_booking(
            reverse("reservation_create"), self.start + shift, self.end + shift
        )

        self.assertContains(response, "Выберите другое время.")
        self.assertEqual(Reservation.objects.count(), 1)

    def test_delete_via_get_is_not_allowed(self):
        item = self.make_booking()

        response = self.client.get(reverse("reservation_delete", args=[item.pk]))

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Reservation.objects.filter(pk=item.pk).exists())
