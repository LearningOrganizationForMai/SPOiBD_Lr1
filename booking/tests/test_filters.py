from datetime import timedelta
from django.urls import reverse
from .common import BookingTestData


class ReservationFilterTests(BookingTestData):
    def setUp(self):
        self.client.force_login(self.owner)
        self.target = self.make_booking(purpose="Проектор на лекцию")
        self.make_booking(equipment=self.laptop, purpose="Ноутбук в тот же день")
        next_day = timedelta(days=1)
        self.next_day = self.make_booking(
            start=self.start + next_day,
            end=self.end + next_day,
            purpose="Проектор завтра",
        )
        self.make_booking(
            user=self.other,
            start=self.end,
            end=self.end + timedelta(hours=1),
            purpose="Чужая заявка на проектор",
        )

    def test_filter_by_equipment_and_day(self):
        response = self.client.get(reverse("reservation_list"), {
            "equipment": self.projector.pk,
            "day": self.start.date().isoformat(),
        })

        self.assertContains(response, self.target.purpose)
        self.assertNotContains(response, "Ноутбук в тот же день")
        self.assertNotContains(response, self.next_day.purpose)

    def test_filter_does_not_show_other_users_reservations(self):
        response = self.client.get(reverse("reservation_list"), {
            "equipment": self.projector.pk,
        })

        self.assertContains(response, self.target.purpose)
        self.assertContains(response, self.next_day.purpose)
        self.assertNotContains(response, "Чужая заявка на проектор")
