# Hotel Room Reservation System (Django)

Implements the assessment rules:
- 97 rooms across 10 floors (1–9 have 10 rooms each, 10th has 7 rooms).
- Horizontal travel: 1 min per adjacent room; vertical travel: 2 min per floor.
- Up to 5 rooms per booking.
- Priority: same floor with minimal span; otherwise cross-floor minimizing total (vertical + horizontal) time.
- UI with input to book N rooms, visualization, randomize occupancy, and reset.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

Open http://localhost:8000

> Rooms are auto-seeded on first page load. Use **Randomize occupancy** and **Reset all** from the UI.
