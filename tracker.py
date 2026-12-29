# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta, datetime

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    count = set()

    for date, name in checkins:
        if name == resolution:
            count.add(date)
    return len(count)


# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(day)
    if len(days) == 0:
        return (0,0)

    days = sorted(days)

    longest = 1
    streak = 1

    for i in range(1, len(days)):
        current = date.fromisoformat(days[i]) # from isoformat makes string an object
        previous = date.fromisoformat(days[i-1])

        if current - previous == timedelta(days = 1):
            streak+=1
        else:
            streak = 1

        if streak > longest:
            longest = streak

    current_streak = 0
    check_date = date.fromisoformat(today)

    if today not in days:
        check_date = check_date - timedelta(days=1)

    while check_date.isoformat() in days:
        current_streak += 1
        check_date -= timedelta(days=1)

    return (longest, current_streak)


# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    days = set()

    for day, name in checkins:
        if name == resolution:
            days.add(day)

    if len(days) == 0:
        return (0, 0)

    days = sorted(days)

    first_date = date.fromisoformat(days[0])
    today_date = date.fromisoformat(today)

    if today in days:
        end_date = today_date
    else:
        end_date = today_date - timedelta(days=1)

    longest = 0
    streak = 0
    freezes = set()

    check_date = first_date

    while check_date <= end_date:
        if check_date.isoformat() in days:
            streak += 1

            if streak > longest:
                longest = streak

        else:
            month = (check_date.year, check_date.month)

            if month not in freezes:
                freezes.add(month)
            else:
                streak = 0

        check_date += timedelta(days=1)

    return (longest, streak)


# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    weeks = {}

    for day, name in checkins:
        if name == resolution:
            check_date = date.fromisoformat(day)
            monday = check_date - timedelta(days=check_date.weekday())

            if monday not in weeks:
                weeks[monday] = set()

            weeks[monday].add(day)

    if len(weeks) == 0:
        return (0, 0)

    today_date = date.fromisoformat(today)
    current_week = today_date - timedelta(days=today_date.weekday())

    first_week = min(weeks)

    longest = 0
    streak = 0

    check_week = first_week

    while check_week <= current_week:
        if check_week in weeks and len(weeks[check_week]) >= per_week:
            streak += 1

            if streak > longest:
                longest = streak

        else:
            if check_week != current_week:
                streak = 0

        check_week += timedelta(days=7)

    return (longest, streak)



# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    checkins = []
    bad_lines = []

    today_date = date.fromisoformat(today)

    for i in range(len(lines)):
        line = lines[i].strip().lower()

        if line.count(",") != 1:
            bad_lines.append(i + 1)
            continue

        day, name = line.split(",")
        day = day.strip()
        name = name.strip()

        if day == "undo":
            if name not in goals:
                bad_lines.append(i + 1)
                continue

            found = False

            for j in range(len(checkins) - 1, -1, -1):
                if checkins[j][1] == name:
                    checkins.pop(j)
                    found = True
                    break

            if not found:
                bad_lines.append(i + 1)

            continue

        if name not in goals:
            bad_lines.append(i + 1)
            continue

        try:
            if "/" in day:
                parts = day.split("/")

                if (len(parts) != 3 or len(parts[2]) != 4
                        or not parts[0].isdigit()
                        or not parts[1].isdigit()
                        or not parts[2].isdigit()):
                    bad_lines.append(i + 1)
                    continue

                check_date = datetime.strptime(day, "%m/%d/%Y").date()

            else:
                if len(day) != 10:
                    bad_lines.append(i + 1)
                    continue

                check_date = date.fromisoformat(day)

                if check_date.isoformat() != day:
                    bad_lines.append(i + 1)
                    continue

            if check_date > today_date:
                bad_lines.append(i + 1)
                continue

            checkins.append((check_date.isoformat(), name))

        except ValueError:
            bad_lines.append(i + 1)

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, bad_lines = clean_log(lines, goals, today)

    results = []

    for resolution in goals:
        days = days_done(checkins, resolution)

        if goals[resolution] == "daily":
            longest, current = freeze_streaks(
                checkins, resolution, today
            )
            unit = "days"

        else:
            longest, current = weekly_streaks(
                checkins, resolution, goals[resolution], today
            )
            unit = "weeks"

        results.append(
            (resolution, days, longest, current, unit)
        )

    results.sort(key=lambda row: (-row[1], row[0]))

    return results

def friendly_report(lines, goals, today):
    results = report(lines, goals, today)

    for resolution, days, longest, current, unit in results:
        print(f"{resolution}: {days} days done, longest streak {longest} {unit}, current streak {current} {unit}.")



if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
    friendly_report(RAW_LOG, GOALS, TODAY)