from datetime import timedelta

from django.urls import reverse

from .common import BookingTestData


class ReservationAPITests(BookingTestData):
    def test_authenticated_user_gets_empty_json_array(self):
        self.client.force_login(self.owner)

        response = self.client.get(reverse("reservation_api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_api_rejects_anonymous_user(self):
        response = self.client.get(reverse("reservation_api"))

        self.assertEqual(response.status_code, 403)
        self.assertIn("detail", response.json())

    def test_api_returns_expected_json_fields(self):
        item = self.make_booking(purpose="Проверка API")
        self.client.force_login(self.owner)

        response = self.client.get(reverse("reservation_api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        payload = response.json()
        self.assertIsInstance(payload, list)
        self.assertEqual(payload, [{
            "id": item.pk,
            "purpose": "Проверка API",
            "confirmed": True,
        }])
        self.assertIs(payload[0]["confirmed"], True)

    def test_api_returns_only_current_users_reservations(self):
        own = self.make_booking()
        foreign = self.make_booking(
            user=self.other, start=self.end, end=self.end + timedelta(hours=1)
        )
        self.client.force_login(self.owner)

        response = self.client.get(reverse("reservation_api"))

        self.assertEqual(response.status_code, 200)
        ids = [row["id"] for row in response.json()]
        self.assertEqual(ids, [own.pk])
        self.assertNotIn(foreign.pk, ids)
