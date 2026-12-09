import { postJson } from "./api.js";

export function sendContactMessage(message) {
  return postJson("/contact", message);
}
