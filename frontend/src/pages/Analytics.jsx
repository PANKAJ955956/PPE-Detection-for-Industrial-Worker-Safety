import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Legend, PieChart, Pie, Cell } from 'recharts';
import { BarChart3, PieChart as PieIcon, TrendingUp } from 'lucide-react';

const COLORS = ['#10b981', '#f59e0b', '#ef4444', '#3b82f6'];

const Analytics = () => {
  const [data, setData] = useState({
    complianceByZone: [
      { name: 'Zone A (Assembly)', compliant: 94, violations: 6 },
      { name: 'Zone B (Machine)', compliant: 86, violations: 14 },
      { name: 'Zone C (Hazardous)', compliant: 78, violations: 22 }
    ],
    ppeCategoryData: [
      { name: 'HELMET', usage: 92 },
      { name: 'VEST', usage: 90 },
      { name: 'GLOVES', usage: 78 },
      { name: 'GOGGLES', usage: 85 },
      { name: 'BOOTS', usage: 95 }
    ],
    incidentsPie: [
      { name: 'SAFE', value: 75 },
      { name: 'WARNING', value: 15 },
      { name: 'VIOLATION', value: 7 },
      { name: 'CRITICAL', value: 3 }
    ]
  });

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-white font-sans">Compliance Reports & Analytics</h1>
        <p className="text-gray-400 mt-1">Cross-sectional study of protective wear usage rates and incident records</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* PPE Category Usage Rates Bar Chart */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <h2 className="text-lg font-bold text-white mb-6 flex items-center gap-2">
            <BarChart3 className="h-5 w-5 text-safeGreen" /> PPE Category Compliance Rates
          </h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.ppeCategoryData}>
                <XAxis dataKey="name" stroke="#6b7280" style={{ fontSize: 11 }} />
                <YAxis stroke="#6b7280" style={{ fontSize: 11 }} domain={[0, 100]} />
                <Tooltip contentStyle={{ backgroundColor: "#1F2937", border: "1px solid #374151", color: "#fff" }} />
                <Bar dataKey="usage" fill="#10b981" name="Compliance Rate (%)" radius={[4, 4, 0, 0]}>
                  {data.ppeCategoryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.usage >= 90 ? '#10b981' : entry.usage >= 80 ? '#3b82f6' : '#f59e0b'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Incidents Pie Chart */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <h2 className="text-lg font-bold text-white mb-6 flex items-center gap-2">
            <PieIcon className="h-5 w-5 text-warningOrange" /> Severity Distribution Ratio
          </h2>
          <div className="h-72 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.incidentsPie}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {data.incidentsPie.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Zone Comparison Stacking Bar Chart */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md lg:col-span-2">
          <h2 className="text-lg font-bold text-white mb-6 flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-blue-400" /> Comparative Zone Compliance study
          </h2>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.complianceByZone}>
                <XAxis dataKey="name" stroke="#6b7280" style={{ fontSize: 11 }} />
                <YAxis stroke="#6b7280" style={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "#1F2937", border: "1px solid #374151", color: "#fff" }} />
                <Legend />
                <Bar dataKey="compliant" stackId="a" fill="#10b981" name="Compliant (%)" />
                <Bar dataKey="violations" stackId="a" fill="#ef4444" name="Violations (%)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
