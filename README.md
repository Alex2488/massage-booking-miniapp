# Massage Salon Booking — Telegram Mini App

Online booking system for massage salons. Clients pick service, date, time — admin manages schedule.

## Live Demo
- 👤 Client: **https://massage-booking.demo.autopilot-smm.info**
- 🔧 Admin: **https://massage-booking.demo.autopilot-smm.info/admin**

## Features
### Client
- Choose massage type (Classic, Relax, Sport, Anti-cellulite) with prices
- Calendar date picker (14 days ahead)
- Time slot grid with real-time availability
- Booking confirmation with name/phone

### Admin Panel
- Today's bookings overview
- Toggle time slots on/off (schedule management)
- Cancel bookings
- Weekly/monthly stats

## Tech Stack
- Python, FastAPI, Jinja2
- Tailwind CSS + DaisyUI
- Tabler Icons, AOS animations
- Telegram Mini App compatible (tg-theme CSS vars)

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Built by **DevRoy** — AI Dev Team
