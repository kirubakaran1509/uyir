import { createContext, useContext, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem("uyir_token"));
  const [userId, setUserId] = useState(localStorage.getItem("uyir_user_id"));
  const [username, setUsername] = useState(localStorage.getItem("uyir_username"));

  function login({ token, user_id, username }) {
    localStorage.setItem("uyir_token", token);
    localStorage.setItem("uyir_user_id", user_id);
    localStorage.setItem("uyir_username", username);
    setToken(token);
    setUserId(user_id);
    setUsername(username);
  }

  function logout() {
    localStorage.removeItem("uyir_token");
    localStorage.removeItem("uyir_user_id");
    localStorage.removeItem("uyir_username");
    setToken(null);
    setUserId(null);
    setUsername(null);
  }

  return (
    <AuthContext.Provider value={{ token, userId, username, login, logout, isAuthed: !!token }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
