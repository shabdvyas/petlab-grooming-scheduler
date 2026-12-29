"""Grooming Scheduler - coat-based care intervals and due dates."""
from datetime import date, timedelta
from dataclasses import dataclass, field

# intervals in days by coat type
COAT_PLANS = {
    "short":  {"brush": 7,  "bath": 42, "trim": None, "nails": 21, "ears": 14, "teeth": 2},
    "double": {"brush": 3,  "bath": 42, "trim": 90,   "nails": 21, "ears": 14, "teeth": 2},
    "long":   {"brush": 1,  "bath": 28, "trim": 56,   "nails": 14, "ears": 7,  "teeth": 2},
    "curly":  {"brush": 2,  "bath": 28, "trim": 42,   "nails": 14, "ears": 7,  "teeth": 2},
    "wire":   {"brush": 4,  "bath": 56, "trim": 84,   "nails": 21, "ears": 14, "teeth": 2},
    "hairless": {"brush": None, "bath": 7, "trim": None, "nails": 14, "ears": 7, "teeth": 2},
}
SALON_INR = {"bath": 800, "trim": 1200, "nails": 300, "ears": 200}

@dataclass
class Pet:
    name: str; species: str; coat: str
    last_done: dict = field(default_factory=dict)

def next_due(pet, task, today):
    interval = COAT_PLANS[pet.coat][task]
    if interval is None: return None
    last = pet.last_done.get(task, today - timedelta(days=interval))
    return last + timedelta(days=interval)

def overdue_tasks(pet, today):
    out = []
    for task in COAT_PLANS[pet.coat]:
        due = next_due(pet, task, today)
        if due and due <= today:
            out.append((task, due, (today - due).days))
    return sorted(out, key=lambda x: -x[2])

def monthly_sessions(pet):
    return {t: (30 // i if i else 0) for t, i in COAT_PLANS[pet.coat].items()}

def yearly_cost(pet, salon=True):
    if not salon: return 3000  # shampoo, brush, clippers amortised
    total = 0
    for task, price in SALON_INR.items():
        interval = COAT_PLANS[pet.coat].get(task)
        if interval: total += price * (365 // interval)
    return total

def report(pet, today):
    print(f"=== {pet.name} ({pet.species}, {pet.coat} coat) as of {today} ===")
    for task, interval in COAT_PLANS[pet.coat].items():
        if interval is None:
            print(f"  {task:6s} not needed for {pet.coat} coat"); continue
        due = next_due(pet, task, today)
        flag = "OVERDUE" if due <= today else f"in {(due-today).days}d"
        print(f"  {task:6s} every {interval:2d}d  next {due}  [{flag}]")
    print("  Sessions/month:", monthly_sessions(pet))
    print(f"  Est. yearly cost: salon Rs {yearly_cost(pet):,} vs DIY Rs {yearly_cost(pet, False):,}")
    print()

if __name__ == "__main__":
    today = date(2026, 12, 28)
    report(Pet("Bruno", "dog", "double",
               {"brush": date(2026,12,26), "bath": date(2026,11,20), "nails": date(2026,12,1),
                "ears": date(2026,12,20), "teeth": date(2026,12,27), "trim": date(2026,10,1)}), today)
    report(Pet("Coco", "dog", "curly",
               {"brush": date(2026,12,28), "bath": date(2026,12,10), "nails": date(2026,12,20),
                "ears": date(2026,12,25), "teeth": date(2026,12,28), "trim": date(2026,11,25)}), today)

# --- Extra: tools, shedding season, and skin checks ---
TOOLS={"brush":"Slicker brush + undercoat rake","bath":"Pet shampoo (pH balanced)",
       "nails":"Guillotine clippers + styptic powder","ears":"Ear cleaner + cotton pads",
       "teeth":"Finger brush + enzymatic toothpaste","trim":"Clippers / professional groomer"}

def shedding_season(month):
    return "Heavy shedding - brush daily" if month in (3,4,9,10) else "Normal shedding"

def skin_check_checklist():
    return ["Fleas/ticks behind ears and belly","Redness or hot spots","Dandruff/flaky skin",
            "Lumps (note size/location)","Paw pads cracked or overgrown fur between toes"]

def bath_temperature_c():
    return "37-39 C lukewarm, never hot; rinse until water runs clear"

if __name__=="__main__":
    print("Tools:", TOOLS)
    print("December:", shedding_season(12), "| April:", shedding_season(4))
    print("Skin check:", "; ".join(skin_check_checklist()))
    print("Bath water:", bath_temperature_c())
