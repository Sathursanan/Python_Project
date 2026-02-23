def kwh_per_day(wattage, hours_per_day):
    """
    kWh = (Watts * Hours) / 1000
    """
    return (wattage * hours_per_day) / 1000


def daily_weekly_monthly_kwh(wattage, hours_per_day):
    daily = kwh_per_day(wattage, hours_per_day)
    weekly = daily * 7
    monthly = daily * 30
    return daily, weekly, monthly


def costs_from_kwh(daily_kwh, weekly_kwh, monthly_kwh, price_per_kwh):
    daily_cost = daily_kwh * price_per_kwh
    weekly_cost = weekly_kwh * price_per_kwh
    monthly_cost = monthly_kwh * price_per_kwh
    return daily_cost, weekly_cost, monthly_cost