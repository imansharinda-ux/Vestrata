export const mapGrid = [
  { code: "AK", row: 0, col: 0 },
  { code: "ME", row: 0, col: 10 },
  { code: "VT", row: 1, col: 9 },
  { code: "NH", row: 1, col: 10 },
  { code: "WA", row: 2, col: 0 },
  { code: "ID", row: 2, col: 1 },
  { code: "MT", row: 2, col: 2 },
  { code: "ND", row: 2, col: 3 },
  { code: "MN", row: 2, col: 4 },
  { code: "IL", row: 2, col: 5 },
  { code: "WI", row: 2, col: 6 },
  { code: "MI", row: 2, col: 7 },
  { code: "NY", row: 2, col: 8 },
  { code: "RI", row: 2, col: 9 },
  { code: "MA", row: 2, col: 10 },
  { code: "OR", row: 3, col: 0 },
  { code: "NV", row: 3, col: 1 },
  { code: "WY", row: 3, col: 2 },
  { code: "SD", row: 3, col: 3 },
  { code: "IA", row: 3, col: 4 },
  { code: "IN", row: 3, col: 5 },
  { code: "OH", row: 3, col: 6 },
  { code: "PA", row: 3, col: 7 },
  { code: "NJ", row: 3, col: 8 },
  { code: "CT", row: 3, col: 9 },
  { code: "CA", row: 4, col: 0 },
  { code: "UT", row: 4, col: 1 },
  { code: "CO", row: 4, col: 2 },
  { code: "NE", row: 4, col: 3 },
  { code: "MO", row: 4, col: 4 },
  { code: "KY", row: 4, col: 5 },
  { code: "WV", row: 4, col: 6 },
  { code: "VA", row: 4, col: 7 },
  { code: "MD", row: 4, col: 8 },
  { code: "DE", row: 4, col: 9 },
  { code: "AZ", row: 5, col: 1 },
  { code: "NM", row: 5, col: 2 },
  { code: "KS", row: 5, col: 3 },
  { code: "AR", row: 5, col: 4 },
  { code: "TN", row: 5, col: 5 },
  { code: "NC", row: 5, col: 6 },
  { code: "SC", row: 5, col: 7 },
  { code: "DC", row: 5, col: 8 },
  { code: "OK", row: 6, col: 3 },
  { code: "LA", row: 6, col: 4 },
  { code: "MS", row: 6, col: 5 },
  { code: "AL", row: 6, col: 6 },
  { code: "GA", row: 6, col: 7 },
  { code: "HI", row: 7, col: 0 },
  { code: "TX", row: 7, col: 3 },
  { code: "FL", row: 7, col: 8 },
];

export const mapModes = [
  { value: "rentControl", label: "Rent control" },
  { value: "landlordFriendly", label: "Landlord-friendly" },
  { value: "propertyTax", label: "Property tax" },
];

export const rentControlLevels = [
  { label: "No rent control", legend: "No rent control (you set the rent)", color: "#5E9E78", badge: "#9CCBA8" },
  { label: "Cities can limit rent", legend: "Some cities limit rent", color: "#C8E2CF", badge: "#DCEAD8" },
  { label: "Statewide rent cap", legend: "State caps yearly increases", color: "#F3DB9A", badge: "#F4E3A8" },
];

export const friendlinessLevels = [
  { label: "Tenant-leaning", color: "#F3DB9A" },
  { label: "Leans tenant", color: "#E6EBC6" },
  { label: "Balanced", color: "#C8E2CF" },
  { label: "Leans landlord", color: "#8FC4A0" },
  { label: "Landlord-friendly", color: "#5E9E78" },
];

export const taxLevels = [
  { label: "Low, under 0.9%", color: "#5E9E78", below: 0.009 },
  { label: "Medium, 0.9% to 1.5%", color: "#C8E2CF", below: 0.015 },
  { label: "High, over 1.5%", color: "#F3DB9A", below: Infinity },
];

export const DARK_TILE_COLOR = "#5E9E78";
