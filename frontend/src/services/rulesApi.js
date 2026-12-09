import { getJson } from "./api.js";

export function fetchStateRules(signal) {
  return getJson("/rules", signal);
}
