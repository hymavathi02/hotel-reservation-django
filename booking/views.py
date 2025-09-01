from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from .models import Room, Booking
from .services import allocate_rooms, compute_total_time
import random

def ensure_rooms_seeded():
    if Room.objects.count() == 97:
        return
    if Room.objects.exists():
        return
    # Floors 1-9: 10 rooms each, numbers x01..x10
    rooms = []
    for floor in range(1, 10):
        for idx in range(1, 11):
            number = f"{floor}{str(idx).zfill(2)}"
            rooms.append(Room(number=number, floor=floor, index_on_floor=idx))
    # Floor 10: 1001-1007 (indices 1..7)
    for idx in range(1, 8):
        number = f"100{idx}"
        rooms.append(Room(number=number, floor=10, index_on_floor=idx))
    Room.objects.bulk_create(rooms)

def index(request):
    ensure_rooms_seeded()
    rooms = Room.objects.order_by('floor', 'index_on_floor')
    latest_booking_id = request.session.pop('latest_booking_id', None)
    latest_rooms = set()
    travel_time = None
    if latest_booking_id:
        try:
            b = Booking.objects.get(id=latest_booking_id)
            latest_rooms = set(b.rooms.values_list('id', flat=True))
            travel_time = b.total_travel_time
        except Booking.DoesNotExist:
            pass

    # Build floors -> room list
    floors = {}
    for r in rooms:
        floors.setdefault(r.floor, []).append(r)

    context = {
        'floors': dict(sorted(floors.items())),
        'travel_time': travel_time,
        'latest_rooms': latest_rooms,
    }
    return render(request, 'booking/index.html', context)

@transaction.atomic
def book_rooms(request):
    ensure_rooms_seeded()
    if request.method == 'POST':
        try:
            n = int(request.POST.get('num_rooms', '1'))
        except ValueError:
            messages.error(request, "Please enter a valid number between 1 and 5.")
            return redirect('index')
        rooms, info = allocate_rooms(n)
        if rooms:
            b = Booking.objects.create(guest_name=request.POST.get('guest_name','Guest'))
            b.rooms.set(rooms)
            b.total_travel_time = compute_total_time(rooms)
            b.save()
            Room.objects.filter(id__in=[r.id for r in rooms]).update(is_booked=True)
            request.session['latest_booking_id'] = b.id
            messages.success(request, f"Booked {n} room(s). Total travel time: {b.total_travel_time} min.")
        else:
            messages.error(request, info)
    return redirect('index')

@transaction.atomic
def randomize(request):
    ensure_rooms_seeded()
    # Clear all bookings/occupancy, then set a random occupancy pattern
    Room.objects.all().update(is_booked=False)
    Booking.objects.all().delete()
    rooms = list(Room.objects.all())
    # randomly book about 30-60% rooms
    p = random.uniform(0.3, 0.6)
    choose = [r for r in rooms if random.random() < p]
    for r in choose:
        r.is_booked = True
    Room.objects.bulk_update(choose, ['is_booked'])
    messages.info(request, f"Randomized occupancy: {len(choose)} rooms marked as booked.")
    return redirect('index')

@transaction.atomic
def reset_all(request):
    ensure_rooms_seeded()
    Room.objects.all().update(is_booked=False)
    Booking.objects.all().delete()
    messages.success(request, "All bookings reset. All rooms are now available.")
    return redirect('index')
