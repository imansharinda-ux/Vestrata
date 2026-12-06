import { deleteJson, getJson, postJson } from "./api.js";

export function fetchListings({ market, maxPrice, sort }, signal) {
  const query = new URLSearchParams({ market, maxPrice: String(maxPrice), sort });
  return getJson("/listings?" + query.toString(), signal);
}

export function fetchSavedProperties(signal) {
  return getJson("/saved", signal);
}

export function fetchSavedCount(signal) {
  return getJson("/saved/count", signal);
}

export function saveProperty(analysis) {
  return postJson("/saved", analysis);
}

export function deleteSavedProperty(id) {
  return deleteJson("/saved/" + id);
}
