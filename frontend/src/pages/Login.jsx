import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Shield, Lock, User } from 'lucide-react';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(username, password);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || "Authentication failed. Check your credentials.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen items-center justify-center bg-[#0B0E14] px-4">
      <div className="w-full max-w-md rounded-2xl border border-gray-800 bg-[#161B22]/70 p-8 shadow-2xl backdrop-blur-md">
        <div className="flex flex-col items-center mb-8">
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-safeGreen/10 text-safeGreen">
            <Shield className="h-8 w-8" />
          </div>
          <h2 className="mt-4 text-2xl font-bold font-sans tracking-tight text-white">PPE Safety Portal</h2>
          <p className="text-sm text-gray-400 mt-1">Enterprise Worker Monitoring Console</p>
        </div>

        {error && (
          <div className="mb-6 rounded-lg bg-red-900/30 border border-red-500/30 p-3 text-sm text-red-400">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2">Username</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-gray-500">
                <User className="h-5 w-5" />
              </span>
              <input
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter username"
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-3 pl-10 pr-4 text-white placeholder-gray-600 outline-none transition duration-200 focus:border-safeGreen/50 focus:ring-1 focus:ring-safeGreen/50"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2">Password</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-gray-500">
                <Lock className="h-5 w-5" />
              </span>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-3 pl-10 pr-4 text-white placeholder-gray-600 outline-none transition duration-200 focus:border-safeGreen/50 focus:ring-1 focus:ring-safeGreen/50"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-safeGreen py-3.5 font-semibold text-darkBg hover:bg-[#00c864] transition duration-200 shadow-lg shadow-safeGreen/20 disabled:opacity-50"
          >
            {loading ? "Authenticating Session..." : "Establish Access Token"}
          </button>
        </form>
      </div>
    </div>
  );
};

export default Login;
