const SCRIPT_URL = "https://accounts.google.com/gsi/client";
const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

let scriptPromise = null;

function loadScript() {
  if (window.google && window.google.accounts) return Promise.resolve();
  if (!scriptPromise) {
    scriptPromise = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = SCRIPT_URL;
      script.async = true;
      script.onload = resolve;
      script.onerror = () => {
        scriptPromise = null;
        reject(new Error("Couldn't load Google sign-in. Check your connection."));
      };
      document.head.appendChild(script);
    });
  }
  return scriptPromise;
}

export function isGoogleConfigured() {
  return Boolean(CLIENT_ID);
}

export async function requestGoogleCredential() {
  if (!CLIENT_ID) {
    throw new Error("Google sign-in is not set up yet. Use your email and password for now.");
  }
  await loadScript();

  return new Promise((resolve, reject) => {
    window.google.accounts.id.initialize({
      client_id: CLIENT_ID,
      callback: (response) => resolve(response.credential),
      cancel_on_tap_outside: true,
    });
    window.google.accounts.id.prompt((notification) => {
      if (notification.isNotDisplayed() || notification.isSkippedMoment()) {
        reject(new Error("Google sign-in was closed. Try again, or use your email."));
      }
    });
  });
}
