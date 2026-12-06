import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { fetchMe, signIn, signInWithGoogleCredential, signUp } from "../services/authApi.js";
import { clearToken, getToken, saveToken } from "../services/session.js";
import { requestGoogleCredential } from "../utils/google.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isChecking, setIsChecking] = useState(Boolean(getToken()));

  useEffect(() => {
    if (!getToken()) return;
    fetchMe()
      .then(setUser)
      .catch((error) => {
        if (error.status === 401) clearToken();
      })
      .finally(() => setIsChecking(false));
  }, []);

  const startSession = useCallback((data, remember = true) => {
    saveToken(data.accessToken, remember);
    setUser(data.user);
    return data;
  }, []);

  const value = useMemo(
    () => ({
      user,
      isChecking,
      isSignedIn: Boolean(user),
      signIn: async (email, password, remember) => startSession(await signIn(email, password), remember),
      signUp: async (details) => startSession(await signUp(details)),
      signInWithGoogle: async () => startSession(await signInWithGoogleCredential(await requestGoogleCredential())),
      updateUser: setUser,
      signOut: () => {
        clearToken();
        setUser(null);
      },
    }),
    [user, isChecking, startSession]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
