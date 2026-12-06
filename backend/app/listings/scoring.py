from app.financial_engine.reference import js_round

PART_MAXIMUMS = {"cashFlow": 30, "return": 25, "risk": 25, "growth": 20}
MAX_REASONS = 3


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def money(amount):
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(js_round(amount)):,}"


def get_score_parts(result, state):
    cash_flow = 30 * clamp((result["cashFlow"] + 200) / 700)
    cap_part = clamp((result["capRate"] * 100 - 3) / 6)
    cash_on_cash_part = clamp(result["cashOnCash"] * 100 / 14)
    return_points = 25 * (cap_part + cash_on_cash_part) / 2
    risk = 25 * (1 - result["risk"] / 100)
    growth = 20 * clamp(state["growthRate"] / 0.05)
    return [js_round(cash_flow), js_round(return_points), js_round(risk), js_round(growth)]


def get_reasons(estimate, result):
    state = estimate["state"]
    helps = []
    hurts = []

    if result["isRental"] and result["cashFlow"] >= 100:
        helps.append(f"Rent covers every cost with {money(result['cashFlow'])} left each month")
    elif result["isRental"] and result["cashFlow"] < 0:
        hurts.append(f"Costs {money(-result['cashFlow'])} more than the rent each month")

    if result["cashOnCash"] >= 0.08:
        helps.append(f"Strong cash-on-cash return: {result['cashOnCash'] * 100:.1f}%")
    if result["isRental"] and result["capRate"] < 0.05:
        hurts.append(f"Low cap rate: {result['capRate'] * 100:.1f}%")

    if result["isRental"] and result["dscr"] >= 1.25:
        helps.append(f"Rent covers the loan comfortably (DSCR {result['dscr']:.2f})")
    elif result["isRental"] and 0 < result["dscr"] < 1:
        hurts.append(f"Rent does not cover the loan (DSCR {result['dscr']:.2f})")

    difference = estimate["value"] - result["price"]
    if difference >= estimate["value"] * 0.02:
        helps.append(f"Price is {money(difference)} below our estimate")
    elif result["price"] > estimate["valueHigh"]:
        hurts.append(f"Price is {money(-difference)} above our estimate")

    high_names = result["hazardInfo"]["highNames"]
    if high_names:
        hurts.append("High " + " & ".join(high_names) + " risk")
    elif result["risk"] < 35:
        helps.append("Low overall risk")

    if state["growthRate"] >= 0.04:
        helps.append(f"{state['name']} home values are growing fast")
    elif state["growthRate"] <= 0.025:
        hurts.append(f"{state['name']} values grow slowly, so less profit from growth")

    if state["taxRate"] >= 0.015:
        hurts.append(f"{state['name']} property tax is high, about {state['taxRate'] * 100:.1f}% a year")

    if not helps:
        helps.append("No big strength stands out at this price")
    return helps[:MAX_REASONS], hurts[:MAX_REASONS]


def get_tip(parts, result):
    ratios = [points / maximum for points, maximum in zip(parts, PART_MAXIMUMS.values())]
    weakest = list(PART_MAXIMUMS)[ratios.index(min(ratios))]
    if weakest == "cashFlow":
        lower_price = result["price"] * 0.05
        saving = result["payment"] * 0.05
        return (
            f"Offering about {money(lower_price)} less would cut the mortgage by about "
            f"{money(saving)} a month and lift the score."
        )
    if weakest == "return":
        return "A lower price or a bigger down payment would raise your return on cash."
    if weakest == "risk":
        return "Get insurance quotes and check the flood zone before you make an offer."
    return "This deal depends on rent, not growth. Make sure the cash flow works on its own."


def build_summary(estimate, result):
    parts = get_score_parts(result, estimate["state"])
    helps, hurts = get_reasons(estimate, result)
    return {
        "score": sum(parts),
        "score_parts": parts,
        "helps": helps,
        "hurts": hurts,
        "tip": get_tip(parts, result),
    }

