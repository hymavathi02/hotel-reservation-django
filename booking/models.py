from django.db import models

class Room(models.Model):
    number = models.CharField(max_length=5, unique=True)
    floor = models.IntegerField()
    index_on_floor = models.IntegerField()  # 1..10 (or 1..7 for floor 10)
    is_booked = models.BooleanField(default=False)

    def __str__(self):
        return self.number

class Booking(models.Model):
    guest_name = models.CharField(max_length=100, default='Guest')
    rooms = models.ManyToManyField(Room, related_name='bookings')
    total_travel_time = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking #{self.id} ({self.guest_name})"
