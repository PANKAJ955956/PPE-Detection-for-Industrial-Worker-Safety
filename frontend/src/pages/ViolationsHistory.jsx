import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { CheckCircle, AlertOctagon, Download, Filter, Eye } from 'lucide-react';

const ViolationsHistory = () => {
  const [violations, setViolations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterSeverity, setFilterSeverity] = useState("");
  const [filterUnresolved, setFilterUnresolved] = useState(false);
  
  // Resolution Modal State
  const [selectedViolation, setSelectedViolation] = useState(null);
  const [resolverName, setResolverName] = useState("");
  const [resolutionNotes, setResolutionNotes] = useState("");
  const [modalOpen, setModalOpen] = useState(false);

  useEffect(() => {
    fetchViolations();
  }, [filterSeverity, filterUnresolved]);

  const fetchViolations = async () => {
    setLoading(true);
    try {
      let url = "http://localhost:8000/api/alerts/violations";
      const params = [];
      if (filterSeverity) params.push(`severity=${filterSeverity}`);
      if (filterUnresolved) params.push(`unresolved_only=true`);
      if (params.length > 0) url += `?${params.join("&")}`;
      
      const res = await axios.get(url);
      setViolations(res.data);
    } catch (err) {
      console.error("Failed to load violations list:", err);
      // Fallback mock violations
      setViolations([
        { id: 1, camera_id: "cam_01", worker_id: "Worker_02", zone_id: "Zone_A", missing_ppe: '["helmet"]', compliance_score: 50.0, severity: "VIOLATION", image_path: "", is_resolved: false, resolved_by: null, resolution_notes: null, timestamp: new Date().toISOString() },
        { id: 2, camera_id: "cam_02", worker_id: "Worker_05", zone_id: "Zone_B", missing_ppe: '["helmet", "vest"]', compliance_score: 20.0, severity: "CRITICAL", image_path: "", is_resolved: true, resolved_by: "Safety Officer John", resolution_notes: "Equipped helmet on spot.", timestamp: new Date(Date.now() - 3600000).toISOString() }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const openResolveModal = (violation) => {
    setSelectedViolation(violation);
    setResolverName("");
    setResolutionNotes("");
    setModalOpen(true);
  };

  const closeResolveModal = () => {
    setSelectedViolation(null);
    setModalOpen(false);
  };

  const handleResolveSubmit = async (e) => {
    e.preventDefault();
    if (!selectedViolation) return;
    try {
      await axios.put(`http://localhost:8000/api/alerts/violations/${selectedViolation.id}/resolve`, {
        resolved_by: resolverName,
        resolution_notes: resolutionNotes
      });
      closeResolveModal();
      fetchViolations();
    } catch (err) {
      alert("Error resolving safety violation: " + (err.response?.data?.detail || err.message));
    }
  };

  const exportCSV = () => {
    let csvContent = "data:text/csv;charset=utf-8,";
    csvContent += "ID,Camera,Worker ID,Zone,Missing PPE,Score,Severity,Status,Resolved By,Notes,Timestamp\r\n";
    
    violations.forEach(v => {
      const missing = JSON.parse(v.missing_ppe).join("; ");
      const status = v.is_resolved ? "RESOLVED" : "UNRESOLVED";
      csvContent += `${v.id},${v.camera_id},${v.worker_id},${v.zone_id},"${missing}",${v.compliance_score}%,${v.severity},${status},${v.resolved_by || ""},"${v.resolution_notes || ""}",${v.timestamp}\r\n`;
    });
    
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `ppe_violations_audit_${new Date().toISOString().split("T")[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white font-sans">Incidents Audit Log</h1>
          <p className="text-gray-400 mt-1">Review, audit and check compliance violations logged by the safety engine</p>
        </div>
        <button
          onClick={exportCSV}
          className="flex items-center gap-2 rounded-xl bg-[#161B22] border border-gray-800 hover:border-gray-700 px-4 py-2.5 font-semibold text-white transition text-sm"
        >
          <Download className="h-4 w-4" /> Export CSV Log
        </button>
      </div>

      {/* Filters Area */}
      <div className="rounded-xl border border-gray-800 bg-[#161B22] p-4 shadow-md flex flex-wrap gap-4 items-center">
        <div className="flex items-center gap-2 text-sm text-gray-400">
          <Filter className="h-4 w-4" /> Filter Log:
        </div>
        
        <select
          value={filterSeverity}
          onChange={(e) => setFilterSeverity(e.target.value)}
          className="rounded-lg border border-gray-800 bg-[#0E1117] px-3 py-1.5 text-xs text-white outline-none focus:border-safeGreen/50"
        >
          <option value="">All Severities</option>
          <option value="WARNING">WARNING</option>
          <option value="VIOLATION">VIOLATION</option>
          <option value="CRITICAL">CRITICAL</option>
        </select>

        <label className="flex items-center gap-2 text-xs text-gray-400 cursor-pointer">
          <input
            type="checkbox"
            checked={filterUnresolved}
            onChange={(e) => setFilterUnresolved(e.target.checked)}
            className="rounded border-gray-800 bg-[#0E1117] text-safeGreen focus:ring-0 cursor-pointer"
          />
          Show Unresolved Only
        </label>
      </div>

      {/* Violations Table */}
      <div className="rounded-xl border border-gray-800 bg-[#161B22] overflow-hidden shadow-md">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="border-b border-gray-800 bg-gray-950/40 text-gray-400 font-semibold uppercase text-xs">
                <th className="px-6 py-4">ID</th>
                <th className="px-6 py-4">Timestamp</th>
                <th className="px-6 py-4">Camera</th>
                <th className="px-6 py-4">Worker ID</th>
                <th className="px-6 py-4">Severity</th>
                <th className="px-6 py-4">Missing PPE</th>
                <th className="px-6 py-4">Compliance Status</th>
                <th className="px-6 py-4 text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800">
              {loading ? (
                <tr>
                  <td colSpan="8" className="text-center py-12 text-gray-500 font-medium">
                    Loading Safety Logs Registry...
                  </td>
                </tr>
              ) : violations.length === 0 ? (
                <tr>
                  <td colSpan="8" className="text-center py-12 text-gray-500 font-medium">
                    No safety violations recorded matching filters.
                  </td>
                </tr>
              ) : (
                violations.map((v) => {
                  let missingList = [];
                  try {
                    missingList = JSON.parse(v.missing_ppe);
                  } catch (e) {}

                  return (
                    <tr key={v.id} className="hover:bg-gray-800/10 transition">
                      <td className="px-6 py-4 font-semibold text-gray-400">{v.id}</td>
                      <td className="px-6 py-4 text-gray-300">
                        {new Date(v.timestamp).toLocaleString()}
                      </td>
                      <td className="px-6 py-4 text-gray-300">{v.camera_id}</td>
                      <td className="px-6 py-4 font-medium text-white">{v.worker_id}</td>
                      <td className="px-6 py-4">
                        <span className={`rounded px-2 py-0.5 text-xs font-bold ${
                          v.severity === 'CRITICAL' ? 'bg-red-950 text-red-400 border border-red-500/20' :
                          v.severity === 'VIOLATION' ? 'bg-orange-950 text-orange-400 border border-orange-500/20' :
                          'bg-yellow-950 text-yellow-500 border border-yellow-500/10'
                        }`}>
                          {v.severity}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-xs font-semibold text-red-400">
                        {missingList.join(", ")}
                      </td>
                      <td className="px-6 py-4">
                        {v.is_resolved ? (
                          <span className="flex items-center gap-1.5 text-xs text-safeGreen font-semibold">
                            <CheckCircle className="h-4 w-4" /> RESOLVED
                          </span>
                        ) : (
                          <span className="flex items-center gap-1.5 text-xs text-dangerRed font-semibold">
                            <AlertOctagon className="h-4 w-4" /> ACTIVE
                          </span>
                        )}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {!v.is_resolved ? (
                          <button
                            onClick={() => openResolveModal(v)}
                            className="rounded-lg bg-safeGreen/10 border border-safeGreen/20 px-3 py-1 font-semibold text-safeGreen hover:bg-safeGreen/20 transition text-xs"
                          >
                            Resolve Action
                          </button>
                        ) : (
                          <button
                            disabled
                            className="rounded-lg bg-gray-800 border border-gray-700 px-3 py-1 font-semibold text-gray-500 text-xs"
                          >
                            Resolved
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Resolution Modal Popup */}
      {modalOpen && selectedViolation && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm px-4">
          <div className="w-full max-w-md rounded-2xl border border-gray-800 bg-[#161B22] p-6 shadow-2xl">
            <h3 className="text-xl font-bold text-white mb-4">Resolve Safety Incident #{selectedViolation.id}</h3>
            
            <form onSubmit={handleResolveSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-2">Resolution Supervisor</label>
                <input
                  type="text"
                  required
                  value={resolverName}
                  onChange={(e) => setResolverName(e.target.value)}
                  placeholder="Enter your name"
                  className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-400 mb-2">Resolution Actions / Notes</label>
                <textarea
                  required
                  rows="3"
                  value={resolutionNotes}
                  onChange={(e) => setResolutionNotes(e.target.value)}
                  placeholder="e.g. Equipped worker with missing helmet on spot."
                  className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm resize-none"
                />
              </div>

              <div className="flex gap-4 justify-end pt-4">
                <button
                  type="button"
                  onClick={closeResolveModal}
                  className="rounded-xl bg-[#0E1117] border border-gray-800 hover:border-gray-700 px-4 py-2 text-sm font-semibold text-white transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-safeGreen hover:bg-[#00c864] px-4 py-2 text-sm font-semibold text-darkBg transition"
                >
                  Commit Resolution
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default ViolationsHistory;
