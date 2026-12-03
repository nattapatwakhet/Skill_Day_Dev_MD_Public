#!/usr/bin/env python3
"""Generate Dart lookup tables of Thai Buddhist holy days + Loy Krathong + Vegetarian Festival.

Usage (needs: pip install pythaidate lunardate):
    python3 festival_lunar_dates.py 2025 2035 > tables.dart

Rules (Thai lunar calendar, full moon = day 15):
  Makha Bucha  = month 3 (month 4 in an athikamat year)
  Visakha      = month 6 (month 7 in an athikamat year)
  Asanha       = month 8 (second month 8 -> pythaidate month 88 in an athikamat year); Khao Phansa = next day
  Ok Phansa    = month 11, Loy Krathong = month 12
  Vegetarian   = Chinese lunar month 9 day 1 (festival runs 9 days)
Verified against announced dates 2024-2026. Future years can differ from the royal calendar by a day: re-check.
"""
import datetime as dt
import sys

from lunardate import LunarDate
from pythaidate import CsDate

start, end = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) == 3 else (2025, 2035)
lunar = {}
d = dt.date(start, 1, 1)
while d <= dt.date(end, 12, 31):
    c = CsDate.fromjulianday(dt.datetime(d.year, d.month, d.day).toordinal() + 1721425)
    lunar[d] = (c.month, c.day, c.leap_month)
    d += dt.timedelta(1)

tables = {k: {} for k in ['makhabuchamonthday', 'visakhabuchamonthday', 'asanhabuchamonthday',
                          'okphansamonthday', 'loykrathongmonthday', 'vegetarianfestivalmonthday']}
for y in range(start, end + 1):
    leap = lunar[dt.date(y, 9, 1)][2]
    full = [(day, v) for day, v in lunar.items() if day.year == y and v[1] == 15]
    pick = lambda m, lo, hi: [day for day, v in full if v[0] == m and lo <= day.month <= hi][0]
    tables['makhabuchamonthday'][y] = pick(4 if leap else 3, 1, 3)
    tables['visakhabuchamonthday'][y] = pick(7 if leap else 6, 4, 6)
    tables['asanhabuchamonthday'][y] = pick(88 if leap else 8, 6, 8)
    tables['okphansamonthday'][y] = pick(11, 9, 11)
    tables['loykrathongmonthday'][y] = pick(12, 10, 12)
    tables['vegetarianfestivalmonthday'][y] = LunarDate(y, 9, 1).to_solar_date()

for name, rows in tables.items():
    print(f"  static const Map<int, (int, int)> {name} = <int, (int, int)>{{")
    for y, day in rows.items():
        print(f"    {y}: ({day.month}, {day.day}),")
    print("  };\n")
