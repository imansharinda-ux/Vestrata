import { getToken } from "./session.js";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";
const NETWORK_ERROR = "We couldn't reach the server. Make sure the backend is running, then try again.";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function readDetail(body) {
  if (!body || !body.detail) return null;
  if (typeof body.detail === "string") return body.detail;
  if (Array.isArray(body.detail) && body.detail[0]) return body.detail[0].msg;
  return null;
}

export async function request(method, path, body, signal) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = "Bearer " + token;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  let response;
  try {
    response = await fetch(API_URL + path, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal,
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new ApiError(NETWORK_ERROR, 0);
  }

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(readDetail(data) || "Something went wrong. Please try again.", response.status);
  }
  return data;
}

export function getJson(path, signal) {
  return request("GET", path, undefined, signal);
}

export function postJson(path, body, signal) {
  return request("POST", path, body, signal);
}

export function putJson(path, body, signal) {
  return request("PUT", path, body, signal);
}

export function patchJson(path, body, signal) {
  return request("PATCH", path, body, signal);
}

export function deleteJson(path, body, signal) {
  return request("DELETE", path, body, signal);
}
