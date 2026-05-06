from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from datetime import datetime, timedelta
import random
import json

app = FastAPI(title="Massage Booking Demo")
templates = Jinja2Templates(directory="/root/demos/massage-booking/templates")

# --- In-memory demo data ---

MASSAGE_TYPES = [
    {"id": "classic", "name": "Класичний масаж", "duration": 60, "price": 800, "icon": "massage"},
    {"id": "relax", "name": "Релакс масаж", "duration": 90, "price": 1200, "icon": "plant-2"},
    {"id": "sport", "name": "Спортивний масаж", "duration": 60, "price": 1000, "icon": "run"},
    {"id": "anticellulite", "name": "Антицелюлітний масаж", "duration": 60, "price": 1100, "icon": "flame"},
]

HOURS = list(range(9, 19))  # 9:00 - 18:00


def generate_demo_bookings():
    bookings = []
    names = [
        "Олена К.", "Марія С.", "Андрій П.", "Ірина В.", "Дмитро Л.",
        "Наталія Б.", "Сергій М.", "Тетяна Д.", "Олексій Г.", "Юлія Р.",
        "Вікторія З.", "Максим Т.", "Анна Ш.", "Павло Н.", "Катерина О.",
    ]
    phones = ["+380 67 ***-**-" + f"{i:02d}" for i in range(10, 30)]
    today = datetime.now().date()
    bid = 1
    for day_offset in range(14):
        date = today + timedelta(days=day_offset)
        if date.weekday() == 6:
            num = random.randint(0, 2)
        else:
            num = random.randint(2, 6)
        booked_hours = random.sample(HOURS, min(num, len(HOURS)))
        for hour in booked_hours:
            mt = random.choice(MASSAGE_TYPES)
            bookings.append({
                "id": bid,
                "date": date.isoformat(),
                "hour": hour,
                "time": f"{hour:02d}:00",
                "client_name": random.choice(names),
                "client_phone": random.choice(phones),
                "massage_type": mt["id"],
                "massage_name": mt["name"],
                "price": mt["price"],
                "status": "confirmed",
            })
            bid += 1
    return bookings


blocked_slots: dict[str, list[int]] = {}

random.seed(42)
bookings = generate_demo_bookings()


def get_booked_hours(date_str: str) -> list[int]:
    return [b["hour"] for b in bookings if b["date"] == date_str]


def get_blocked_hours(date_str: str) -> list[int]:
    return blocked_slots.get(date_str, [])


# --- Routes ---

@app.get("/", response_class=HTMLResponse)
async def client_page(request: Request):
    today = datetime.now().date()
    dates = []
    for i in range(14):
        d = today + timedelta(days=i)
        dates.append({
            "iso": d.isoformat(),
            "day": d.day,
            "weekday": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"][d.weekday()],
            "month": ["січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру"][d.month - 1],
            "is_today": i == 0,
        })
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "massage_types": MASSAGE_TYPES,
            "dates": dates,
            "hours": HOURS,
        },
    )


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    today = datetime.now().date()
    dates = []
    for i in range(14):
        d = today + timedelta(days=i)
        dates.append({
            "iso": d.isoformat(),
            "day": d.day,
            "weekday": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"][d.weekday()],
            "month": ["січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру"][d.month - 1],
            "is_today": i == 0,
        })
    today_str = today.isoformat()
    today_bookings = sorted([b for b in bookings if b["date"] == today_str], key=lambda x: x["hour"])

    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    week_count = len([b for b in bookings if week_start.isoformat() <= b["date"] <= (week_start + timedelta(days=6)).isoformat()])
    month_count = len([b for b in bookings if b["date"] >= month_start.isoformat() and b["date"] <= (month_start.replace(month=month_start.month % 12 + 1, day=1) - timedelta(days=1)).isoformat()])
    total_revenue = sum(b["price"] for b in bookings if b["date"] >= month_start.isoformat())

    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "today_bookings": today_bookings,
            "all_bookings": sorted(bookings, key=lambda x: (x["date"], x["hour"])),
            "dates": dates,
            "hours": HOURS,
            "week_count": week_count,
            "month_count": month_count,
            "total_revenue": total_revenue,
            "total_bookings": len(bookings),
        },
    )


@app.get("/api/slots/{date}")
async def get_slots(date: str):
    booked = get_booked_hours(date)
    blk = get_blocked_hours(date)
    slots = []
    for h in HOURS:
        status = "available"
        if h in booked:
            status = "booked"
        elif h in blk:
            status = "blocked"
        slots.append({"hour": h, "time": f"{h:02d}:00", "status": status})
    return JSONResponse({"date": date, "slots": slots})


@app.post("/api/book")
async def book_slot(request: Request):
    data = await request.json()
    date_str = data.get("date")
    hour = data.get("hour")
    massage_id = data.get("massage_type")
    client_name = data.get("client_name", "Demo User")
    client_phone = data.get("client_phone", "+380 00 000-00-00")

    booked = get_booked_hours(date_str)
    blk = get_blocked_hours(date_str)
    if hour in booked or hour in blk:
        return JSONResponse({"ok": False, "error": "Цей час вже зайнятий"}, status_code=400)

    mt = next((m for m in MASSAGE_TYPES if m["id"] == massage_id), MASSAGE_TYPES[0])
    booking = {
        "id": len(bookings) + 1,
        "date": date_str,
        "hour": hour,
        "time": f"{hour:02d}:00",
        "client_name": client_name,
        "client_phone": client_phone,
        "massage_type": mt["id"],
        "massage_name": mt["name"],
        "price": mt["price"],
        "status": "confirmed",
    }
    bookings.append(booking)
    return JSONResponse({"ok": True, "booking": booking})


@app.post("/api/admin/toggle-slot")
async def toggle_slot(request: Request):
    data = await request.json()
    date_str = data.get("date")
    hour = data.get("hour")
    if date_str not in blocked_slots:
        blocked_slots[date_str] = []
    if hour in blocked_slots[date_str]:
        blocked_slots[date_str].remove(hour)
        return JSONResponse({"ok": True, "status": "unblocked"})
    else:
        blocked_slots[date_str].append(hour)
        return JSONResponse({"ok": True, "status": "blocked"})


@app.post("/api/admin/cancel-booking")
async def cancel_booking(request: Request):
    data = await request.json()
    bid = data.get("id")
    global bookings
    bookings = [b for b in bookings if b["id"] != bid]
    return JSONResponse({"ok": True})
