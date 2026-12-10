import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { demoSignIn, fetchMe, signIn, signOutRequest, signUp } from "./api.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    fetchMe()
      .then((data) => active && setUser(data.user))
      .catch(() => active && setUser(null))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const handler = () => setUser(null);
    window.addEventListener("medilens:signed-out", handler);
    return () => window.removeEventListener("medilens:signed-out", handler);
  }, []);

  const login = useCallback(async (username, password) => {
    const data = await signIn(username, password);
    setUser(data.user);
    return data.user;
  }, []);

  const loginDemo = useCallback(async () => {
    const data = await demoSignIn();
    setUser(data.user);
    return data.user;
  }, []);

  const register = useCallback(async (payload) => {
    const data = await signUp(payload);
    setUser(data.user);
    return data.user;
  }, []);

  const logout = useCallback(async () => {
    try {
      await signOutRequest();
    } catch (error) {}
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, login, loginDemo, register, logout, setUser }),
    [user, loading, login, loginDemo, register, logout]
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
