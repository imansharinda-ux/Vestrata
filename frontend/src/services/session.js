const TOKEN_KEY = "vestrata.token";

function readStorage(storage) {
  try {
    return storage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function getToken() {
  return readStorage(localStorage) || readStorage(sessionStorage);
}

export function saveToken(token, remember = true) {
  clearToken();
  try {
    (remember ? localStorage : sessionStorage).setItem(TOKEN_KEY, token);
  } catch {
    return;
  }
}

export function clearToken() {
  try {
    localStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(TOKEN_KEY);
  } catch {
    return;
  }
}
