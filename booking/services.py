from itertools import combinations, product
from collections import defaultdict
from .models import Room

# Helper to compute horizontal span on a floor for given indices
def span_time(indices):
    if not indices:
        return 0
    return max(indices) - min(indices)

def compute_total_time(rooms):
    if not rooms:
        return 0
    by_floor = defaultdict(list)
    for r in rooms:
        by_floor[r.floor].append(r.index_on_floor)
    floors = sorted(by_floor.keys())
    vertical = 0
    if floors:
        vertical = 2 * (max(floors) - min(floors))
    horizontal = sum(span_time(sorted(idxs)) for idxs in by_floor.values())
    return vertical + horizontal

def best_window_on_floor(available_on_floor, k):
    # available_on_floor: list of Room sorted by index_on_floor
    if len(available_on_floor) < k:
        return None, None  # no solution
    best = None
    best_span = None
    rooms_sorted = sorted(available_on_floor, key=lambda r: r.index_on_floor)
    for i in range(len(rooms_sorted) - k + 1):
        window = rooms_sorted[i:i+k]
        span = window[-1].index_on_floor - window[0].index_on_floor
        if best_span is None or span < best_span or (span == best_span and window[0].index_on_floor < best[0].index_on_floor):
            best = window
            best_span = span
    return best, best_span

def allocate_rooms(k):
    k = int(k)
    if k < 1 or k > 5:
        return None, "You can book between 1 and 5 rooms."
    qs = Room.objects.filter(is_booked=False).order_by('floor', 'index_on_floor')
    by_floor = defaultdict(list)
    for r in qs:
        by_floor[r.floor].append(r)

    # 1) Try single-floor allocation, pick minimal span, then closest to stairs
    best_single = None
    best_single_time = None
    for floor, rooms in by_floor.items():
        window, span = best_window_on_floor(rooms, k)
        if window:
            total_time = span  # vertical = 0 for single floor
            if best_single is None or total_time < best_single_time or (total_time == best_single_time and window[0].index_on_floor < best_single[0].index_on_floor):
                best_single = window
                best_single_time = total_time
    if best_single:
        return best_single, compute_total_time(best_single)

    # 2) Cross-floor allocation: brute-force small search
    # Distribute k across floors; try all subsets of floors that have available rooms
    candidate = None
    candidate_time = None

    floors = sorted(by_floor.keys())
    # generate distributions: tuples of positive ints summing to k, length up to len(floors) and each <= available count
    def gen_partitions(n, max_parts):
        def helper(remaining, start, current):
            if remaining == 0:
                yield tuple(current)
                return
            for x in range(1, remaining+1):
                current.append(x)
                yield from helper(remaining-x, x, current)
                current.pop()
        # We allow any length; we'll map to floors later and prune by availability
        yield from helper(n, 1, [])

    partitions = list(gen_partitions(k, len(floors)))

    for part in partitions:
        parts_len = len(part)
        # choose ordered selections of distinct floors of length parts_len
        for chosen_floors in combinations(floors, parts_len):
            # For each mapping of counts to floors (in increasing floor order)
            valid = True
            floor_to_k = {}
            for f, need in zip(chosen_floors, part):
                if len(by_floor[f]) < need:
                    valid = False
                    break
                floor_to_k[f] = need
            if not valid:
                continue

            # For each floor, pick its best window of 'need' rooms
            pick = []
            feasible = True
            for f in chosen_floors:
                window, _ = best_window_on_floor(by_floor[f], floor_to_k[f])
                if not window:
                    feasible = False
                    break
                pick.extend(window)
            if not feasible:
                continue

            total_time = compute_total_time(pick)
            if candidate is None or total_time < candidate_time:
                candidate = pick
                candidate_time = total_time
            elif candidate is not None and total_time == candidate_time:
                # tie-breaker: choose allocation with smaller vertical, then more left-leaning
                cf = sorted({r.floor for r in pick})
                ccf = sorted({r.floor for r in candidate})
                vert_pick = 2 * (max(cf) - min(cf))
                vert_cand = 2 * (max(ccf) - min(ccf))
                if vert_pick < vert_cand:
                    candidate = pick
                    candidate_time = total_time
                elif vert_pick == vert_cand:
                    # left-leaning: lower min room number
                    if min(r.index_on_floor for r in pick) < min(r.index_on_floor for r in candidate):
                        candidate = pick
                        candidate_time = total_time

    if candidate:
        return candidate, candidate_time

    return None, "Not enough available rooms to fulfill the request."
