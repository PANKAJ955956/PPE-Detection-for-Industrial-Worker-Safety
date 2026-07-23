import React, { createContext, useState, useEffect, useContext } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token") || null);
  const [refreshToken, setRefreshToken] = useState(localStorage.getItem("refreshToken") || null);
  const [loading, setLoading] = useState(true);

  const API_BASE = "http://localhost:8000/api";

  useEffect(() => {
    if (token) {
      // Decode user from localStorage or query backend profile
      axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;
      fetchUserProfile();
    } else {
      delete axios.defaults.headers.common["Authorization"];
      setUser(null);
      setLoading(false);
    }
  }, [token]);

  const fetchUserProfile = async () => {
    try {
      const res = await axios.get(`${API_BASE}/users/me`);
      setUser(res.data);
    } catch (err) {
      console.error("Failed to restore user session token:", err);
      logout();
    } finally {
      setLoading(false);
    }
  };

  const login = async (username, password) => {
    const formData = new FormData();
    formData.append("username", username);
    formData.append("password", password);

    const res = await axios.post(`${API_BASE}/auth/login`, formData, {
      headers: { "Content-Type": "multipart/form-data" }
    });

    const { access_token, refresh_token, user: userData } = res.data;
    
    setToken(access_token);
    setRefreshToken(refresh_token);
    setUser(userData);
    
    localStorage.setItem("token", access_token);
    localStorage.setItem("refreshToken", refresh_token);
    axios.defaults.headers.common["Authorization"] = `Bearer ${access_token}`;
    return userData;
  };

  const logout = () => {
    setToken(null);
    setRefreshToken(null);
    setUser(null);
    localStorage.removeItem("token");
    localStorage.removeItem("refreshToken");
    delete axios.defaults.headers.common["Authorization"];
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
