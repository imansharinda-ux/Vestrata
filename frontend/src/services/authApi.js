import { deleteJson, getJson, patchJson, postJson, putJson } from "./api.js";

export function signUp(details) {
  return postJson("/auth/signup", details);
}

export function signIn(email, password) {
  return postJson("/auth/login", { email, password });
}

export function signInWithGoogleCredential(credential) {
  return postJson("/auth/google", { credential });
}

export function fetchMe() {
  return getJson("/auth/me");
}

export function updateMe(changes) {
  return patchJson("/auth/me", changes);
}

export function changePassword(currentPassword, newPassword) {
  return putJson("/auth/me/password", { currentPassword, newPassword });
}

export function updatePreferences(preferences) {
  return putJson("/auth/me/preferences", preferences);
}

export function checkUsernameAvailable(username, signal) {
  return getJson("/auth/username-available?username=" + encodeURIComponent(username), signal);
}

export function exportMyData() {
  return getJson("/auth/me/export");
}

export function deleteMyAccount() {
  return deleteJson("/auth/me", { confirm: "DELETE" });
}
