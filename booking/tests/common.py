from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from booking.models import Equipment, Reservation


class BookingTestData(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.owner = user_model.objects.create_user(username="owner")
        cls.other = user_model.objects.create_user(username="other")
        cls.projector = Equipment.objects.create(
            name="Проектор", inventory_number="PR-001"
        )
        cls.laptop = Equipment.objects.create(
            name="Ноутбук", inventory_number="NB-001"
        )
        cls.start = timezone.make_aware(datetime(2027, 3, 15, 10, 0))
        cls.end = cls.start + timedelta(hours=2)

    def make_booking(self, **changes):
        data = {
            "user": self.owner,
            "equipment": self.projector,
            "start": self.start,
            "end": self.end,
            "purpose": "Учебная бронь",
        }
        data.update(changes)
        item = Reservation(**data)
        item.full_clean()
        item.save()
        return item
