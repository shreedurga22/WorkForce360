import { createContext, useContext, useState } from "react";
import client from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [username, setUsername] = useState(localStorage.getItem("username"));

  const login = async (uname, password) => {
    const res = await client.post("/auth/login", { username: uname, password });
    localStorage.setItem("access_token", res.data.access_token);
    localStorage.setItem("username", res.data.user.username);
    setUsername(res.data.user.username);
  };

  const logout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("username");
    setUsername(null);
  };

  const isAuthenticated = !!localStorage.getItem("access_token");

  return (
    <AuthContext.Provider value={{ username, isAuthenticated, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
