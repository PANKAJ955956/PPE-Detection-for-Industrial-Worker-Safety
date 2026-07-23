import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, BarChart, Bar, Cell } from 'recharts';
import { Users, AlertTriangle, ShieldCheck, Video, HelpCircle } from 'lucide-react';

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_workers: 0,
    total_violations: 0,
    avg_compliance_score: 100.0,
    severity_distribution: { warning: 0, violation: 0, critical: 0 },
    top_unsafe_cameras: [],
    missing_ppe_distribution: {},
    hourly_trend: []
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStatistics();
  }, []);

  const fetchStatistics = async () => {
    try {
      const res = await axios.get("http://localhost:8000/api/statistics");
      setStats(res.data);
    } catch (err) {
      console.error("Failed to load statistics from API:", err);
      // Fallback mock stats for offline presentation
      setStats({
        total_workers: 18,
        total_violations: 4,
        avg_compliance_score: 87.5,
        severity_distribution: { warning: 2, violation: 1, critical: 1 },
        top_unsafe_cameras: [
          { camera_id: "cam_02", count: 12 },
          { camera_id: "cam_03", count: 8 }
        ],
        missing_ppe_distribution: {
          "helmet": 14,
          "vest": 9,
          "gloves": 5,
          "goggles": 2
        },
        hourly_trend: [
          { hour: "08:00", violations_count: 1 },
          { hour: "10:00", violations_count: 4 },
          { hour: "12:00", violations_count: 2 },
          { hour: "14:00", violations_count: 5 },
          { hour: "16:00", violations_count: 3 },
          { hour: "18:00", violations_count: 1 }
        ]
      });
    } finally {
      setLoading(false);
    }
  };

  const ppeChartData = Object.entries(stats.missing_ppe_distribution).map(([key, value]) => ({
    name: key.toUpperCase(),
    violations: value
  }));

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-white font-sans">Plant Overview</h1>
        <p className="text-gray-400 mt-1">Real-time protective gear compliance & incident summary metrics</p>
      </div>

      {/* KPI Stats Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {/* Compliance Rating Card */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-400">Compliance Rate</span>
            <span className="rounded-lg bg-green-500/10 p-2 text-green-400">
              <ShieldCheck className="h-6 w-6" />
            </span>
          </div>
          <div className="mt-4 flex items-baseline">
            <span className="text-3xl font-bold tracking-tight text-green-400">
              {stats.avg_compliance_score}%
            </span>
          </div>
        </div>

        {/* Total Workers Card */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-400">Workers Monitored</span>
            <span className="rounded-lg bg-blue-500/10 p-2 text-blue-400">
              <Users className="h-6 w-6" />
            </span>
          </div>
          <div className="mt-4 flex items-baseline">
            <span className="text-3xl font-bold tracking-tight text-white">
              {stats.total_workers}
            </span>
          </div>
        </div>

        {/* Active Violations Card */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-400">Active Violations</span>
            <span className="rounded-lg bg-red-500/10 p-2 text-red-400">
              <AlertTriangle className="h-6 w-6" />
            </span>
          </div>
          <div className="mt-4 flex items-baseline">
            <span className="text-3xl font-bold tracking-tight text-red-500">
              {stats.total_violations}
            </span>
          </div>
        </div>

        {/* Active Streams Card */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-400">CCTV Camera Feeds</span>
            <span className="rounded-lg bg-yellow-500/10 p-2 text-yellow-400">
              <Video className="h-6 w-6" />
            </span>
          </div>
          <div className="mt-4 flex items-baseline">
            <span className="text-3xl font-bold tracking-tight text-white">
              3
            </span>
            <span className="text-sm text-gray-400 ml-2">/ 3 streams</span>
          </div>
        </div>
      </div>

      {/* Visual Analytics Plots */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Hourly Trend Line Chart */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <h2 className="text-lg font-bold text-white mb-6">Incidents Timeline (Today)</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={stats.hourly_trend}>
                <defs>
                  <linearGradient id="colorViolations" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#FF1744" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#FF1744" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="hour" stroke="#6b7280" style={{ fontSize: 11 }} />
                <YAxis stroke="#6b7280" style={{ fontSize: 11 }} allowDecimals={false} />
                <Tooltip contentStyle={{ backgroundColor: "#1F2937", border: "1px solid #374151", color: "#fff" }} />
                <Area type="monotone" dataKey="violations_count" name="Violations" stroke="#FF1744" strokeWidth={2} fillOpacity={1} fill="url(#colorViolations)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Missing PPE Bar Chart */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <h2 className="text-lg font-bold text-white mb-6">Violations by PPE Category</h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ppeChartData}>
                <XAxis dataKey="name" stroke="#6b7280" style={{ fontSize: 11 }} />
                <YAxis stroke="#6b7280" style={{ fontSize: 11 }} allowDecimals={false} />
                <Tooltip contentStyle={{ backgroundColor: "#1F2937", border: "1px solid #374151", color: "#fff" }} />
                <Bar dataKey="violations" name="Missing instances">
                  {ppeChartData.map((entry, idx) => (
                    <Cell key={`cell-${idx}`} fill={idx % 2 === 0 ? "#FF9100" : "#FF1744"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
