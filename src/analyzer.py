def summarize_subscriptions(subscriptions):
    if not subscriptions:
        return {
            "count": 0,
            "monthly_total": 0.0,
            "annual_total": 0.0,
            "average_cost": 0.0,
            "highest": None,
        }

    costs = [float(sub["cost"]) for sub in subscriptions]
    monthly_total = round(sum(costs), 2)
    highest_sub = max(subscriptions, key=lambda s: float(s["cost"]))

    return {
        "count": len(subscriptions),
        "monthly_total": monthly_total,
        "annual_total": round(monthly_total * 12, 2),
        "average_cost": round(monthly_total / len(subscriptions), 2),
        "highest": highest_sub["service"],
    }