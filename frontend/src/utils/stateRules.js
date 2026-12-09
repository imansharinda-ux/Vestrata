import { rentControlLevels, friendlinessLevels, taxLevels } from "../data/stateRules.js";

export function getTaxLevel(taxRate) {
  return taxLevels.find((level) => taxRate < level.below);
}

export function getTileColor(rule, mode) {
  if (mode === "rentControl") return rentControlLevels[rule.rentControl].color;
  if (mode === "landlordFriendly") return friendlinessLevels[rule.landlordFriendly - 1].color;
  return getTaxLevel(rule.taxRate).color;
}

export function getLegend(mode) {
  if (mode === "rentControl") {
    return { title: "Rent control", items: rentControlLevels.map((level) => ({ label: level.legend, color: level.color })) };
  }
  if (mode === "landlordFriendly") {
    return { title: "Landlord-friendly", items: friendlinessLevels };
  }
  return { title: "Property tax", items: taxLevels };
}

export function formatRate(rate) {
  return (rate * 100).toFixed(2).replace(/0$/, "") + "%";
}

function getUnpaidRentNotice(days) {
  return days <= 1 ? "Right away" : days + " days";
}

function getMeaning(rules) {
  let meaning =
    "You can set and raise rent freely, with proper notice. We use normal market growth for future rent.";
  if (rules.rentControl === 2) {
    meaning = "You can raise rent once a year, but only up to the state cap. We use the cap when we predict future rent.";
  } else if (rules.rentControl === 1) {
    meaning = "Check the city before you buy. Some cities here limit how much you can raise rent.";
  }

  if (rules.taxRate >= 0.015) {
    meaning += " Property tax is high here, so it takes a big share of your rent.";
  } else if (rules.insuranceRate >= 0.01) {
    meaning += " Insurance is expensive here, so we count it carefully.";
  }

  return meaning;
}

function formatReviewed(date) {
  return new Date(date).toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

export function getStateSummary(rules) {
  const rentControl = rentControlLevels[rules.rentControl];

  return {
    code: rules.code,
    name: rules.name,
    reviewed: formatReviewed(rules.updatedAt),
    note: rules.note,
    rentControlLabel: rentControl.label,
    rentControlBadge: rentControl.badge,
    landlordFriendly: rules.landlordFriendly,
    meaning: getMeaning(rules),
    facts: [
      { label: "Security deposit limit", value: rules.depositLimit, note: "Most you can ask for" },
      { label: "Return the deposit within", value: rules.depositReturnDays + " days", note: "After the tenant moves out" },
      { label: "Notice for unpaid rent", value: getUnpaidRentNotice(rules.unpaidRentNoticeDays), note: "Before you can file to evict" },
      { label: "Notice to enter", value: rules.entryNotice, note: "Before visiting the home" },
      { label: "Property tax", value: formatRate(rules.taxRate), note: "Of home value per year" },
      { label: "Insurance", value: formatRate(rules.insuranceRate), note: "Of home value per year, on average" },
    ],
  };
}
