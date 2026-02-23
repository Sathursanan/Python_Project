from calculation import daily_weekly_monthly_kwh, costs_from_kwh

APPLIANCES_FILE = "appliances.txt"
COST_REPORT_FILE = "cost_report.txt"
MONTHLY_FORECAST_FILE = "monthly_forecast.txt"


def prompt_float(message, min_value=None):
    while True:
        raw = input(message).strip()
        try:
            value = float(raw)
            if min_value is not None and value <= min_value:
                print(f"Error: value must be greater than {min_value}. Try again.")
                continue
            return value
        except ValueError:
            print("Error: please enter a valid number (example: 0.12).")


def load_appliances(filename):
    devices = []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                parts = [p.strip() for p in line.split(",")]
                if len(parts) != 5:
                    print(f"Skipping line {line_num}: expected 5 values, got {len(parts)}")
                    continue

                device_id, name, wattage, hours, room = parts

                try:
                    wattage = float(wattage)
                    hours = float(hours)
                except ValueError:
                    print(f"Skipping line {line_num}: wattage/hours must be numbers.")
                    continue

                # Basic validation (error handling requirement)
                if wattage <= 0:
                    print(f"Skipping line {line_num}: wattage must be > 0.")
                    continue
                if hours < 0:
                    print(f"Skipping line {line_num}: hours must be >= 0.")
                    continue

                devices.append({
                    "device_id": device_id,
                    "name": name,
                    "wattage": wattage,
                    "hours": hours,
                    "room": room
                })
    except FileNotFoundError:
        print(f"Error: '{filename}' not found. Create it first (see example).")

    return devices


def find_high_kwh_devices(devices, threshold_kwh_per_day):
    high = []
    for d in devices:
        daily_kwh, _, _ = daily_weekly_monthly_kwh(d["wattage"], d["hours"])
        if daily_kwh > threshold_kwh_per_day:
            high.append((d, daily_kwh))
    return high


def efficiency_suggestions(device):
    suggestions = []

    # Example required: if left on > 12 hours/day
    if device["hours"] > 12:
        suggestions.append("Use Power Saving Mode or turn it off when not needed (>12 hrs/day).")

    # Extra simple suggestions
    if device["wattage"] >= 1500 and device["hours"] > 2:
        suggestions.append("High wattage device: reduce usage time or consider an efficient model.")

    if device["hours"] == 0:
        suggestions.append("If this device is unused, consider unplugging to avoid standby power.")

    return suggestions


def build_cost_report(devices, price_per_kwh):
    report_rows = []
    total_daily = total_weekly = total_monthly = 0.0

    for d in devices:
        daily_kwh, weekly_kwh, monthly_kwh = daily_weekly_monthly_kwh(d["wattage"], d["hours"])
        daily_cost, weekly_cost, monthly_cost = costs_from_kwh(
            daily_kwh, weekly_kwh, monthly_kwh, price_per_kwh
        )

        total_daily += daily_cost
        total_weekly += weekly_cost
        total_monthly += monthly_cost

        report_rows.append({
            "device": d,
            "daily_kwh": daily_kwh,
            "weekly_kwh": weekly_kwh,
            "monthly_kwh": monthly_kwh,
            "daily_cost": daily_cost,
            "weekly_cost": weekly_cost,
            "monthly_cost": monthly_cost
        })

    totals = {"daily": total_daily, "weekly": total_weekly, "monthly": total_monthly}
    return report_rows, totals


def save_cost_report(filename, report_rows, totals, price_per_kwh):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"Price per kWh: {price_per_kwh:.4f}\n")
        f.write("-" * 80 + "\n")
        f.write(f"{'ID':<6}{'Device':<20}{'Room':<15}{'kWh/day':>10}{'$/month':>12}\n")
        f.write("-" * 80 + "\n")

        for row in report_rows:
            d = row["device"]
            f.write(
                f"{d['device_id']:<6}{d['name']:<20}{d['room']:<15}"
                f"{row['daily_kwh']:>10.2f}{row['monthly_cost']:>12.2f}\n"
            )

        f.write("-" * 80 + "\n")
        f.write(f"TOTAL daily cost:   ${totals['daily']:.2f}\n")
        f.write(f"TOTAL weekly cost:  ${totals['weekly']:.2f}\n")
        f.write(f"TOTAL monthly cost: ${totals['monthly']:.2f}\n")


def room_monthly_totals(report_rows):
    room_totals = {}
    for row in report_rows:
        room = row["device"]["room"]
        room_totals[room] = room_totals.get(room, 0.0) + row["monthly_cost"]
    return room_totals


def save_monthly_forecast(filename, room_totals):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("Monthly Forecast (Cost by Room)\n")
        f.write("-" * 40 + "\n")
        f.write(f"{'Room':<25}{'Expected $/month':>15}\n")
        f.write("-" * 40 + "\n")
        for room in sorted(room_totals):
            f.write(f"{room:<25}{room_totals[room]:>15.2f}\n")


def main():
    devices = load_appliances(APPLIANCES_FILE)
    if not devices:
        print("No devices loaded. Fix appliances.txt and run again.")
        return

    price_per_kwh = prompt_float("Enter price per kWh (example 0.12): ", min_value=0)
    threshold = prompt_float("Enter daily kWh threshold to flag devices (example 2.0): ", min_value=0)

    # Find high usage
    high = find_high_kwh_devices(devices, threshold)
    if high:
        print("\nDevices above threshold (daily kWh):")
        for d, daily_kwh in high:
            print(f"- {d['name']} in {d['room']}: {daily_kwh:.2f} kWh/day")
    else:
        print("\nNo devices above the threshold.")

    # Build and save reports
    report_rows, totals = build_cost_report(devices, price_per_kwh)
    save_cost_report(COST_REPORT_FILE, report_rows, totals, price_per_kwh)
    print(f"\nSaved: {COST_REPORT_FILE}")

    room_totals = room_monthly_totals(report_rows)
    save_monthly_forecast(MONTHLY_FORECAST_FILE, room_totals)
    print(f"Saved: {MONTHLY_FORECAST_FILE}")

    # Efficiency suggestions
    print("\nEfficiency suggestions:")
    any_suggestions = False
    for d in devices:
        sug = efficiency_suggestions(d)
        if sug:
            any_suggestions = True
            print(f"\n{d['name']} ({d['room']}):")
            for s in sug:
                print(f"  - {s}")

    if not any_suggestions:
        print("No suggestions right now.")


if __name__ == "__main__":
    main()