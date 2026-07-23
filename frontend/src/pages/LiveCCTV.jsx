import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Play, Square, AlertTriangle, ShieldCheck, HelpCircle } from 'lucide-react';

const LiveCCTV = () => {
  const [cameras, setCameras] = useState([]);
  const [selectedCameraId, setSelectedCameraId] = useState("");
  const [running, setRunning] = useState(false);
  const [complianceSummary, setComplianceSummary] = useState(null);
  const [activeViolators, setActiveViolators] = useState([]);
  
  const ws = useRef(null);
  const canvasRef = useRef(null);
  const animationFrameId = useRef(null);

  useEffect(() => {
    fetchCameras();
    return () => {
      stopStream();
    };
  }, []);

  const fetchCameras = async () => {
    try {
      const res = await axios.get("http://localhost:8000/api/cameras");
      setCameras(res.data);
      if (res.data.length > 0) {
        setSelectedCameraId(res.data[0].id);
      }
    } catch (err) {
      console.error("Failed to load cameras list:", err);
      // Fallback local options
      const fallbackCams = [
        { id: "cam_01", name: "Assembly floor 1", zone_id: "Zone_A" },
        { id: "cam_02", name: "Shop floor 2", zone_id: "Zone_B" },
        { id: "cam_03", name: "Restricted Zone 3", zone_id: "Zone_C" }
      ];
      setCameras(fallbackCams);
      setSelectedCameraId(fallbackCams[0].id);
    }
  };

  const startStream = () => {
    if (!selectedCameraId) return;
    setRunning(true);
    
    // Connect WebSocket
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//localhost:8000/api/live/stream/${selectedCameraId}`;
    
    ws.current = new WebSocket(wsUrl);
    
    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.frame) {
        drawFrame(data.frame);
      }
      if (data.compliance) {
        setComplianceSummary(data.compliance);
        // Extract violators
        const violators = data.compliance.workers.filter(w => w.status !== "SAFE");
        setActiveViolators(violators);
      }
    };
    
    ws.current.onclose = () => {
      setRunning(false);
      clearCanvas();
    };
    
    ws.current.onerror = (err) => {
      console.error("WebSocket stream encounter error:", err);
      stopStream();
    };
  };

  const stopStream = () => {
    if (ws.current) {
      ws.current.close();
    }
    setRunning(false);
    setComplianceSummary(null);
    setActiveViolators([]);
    clearCanvas();
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    if (canvas) {
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = "#111827";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = "#6B7280";
      ctx.font = "16px Inter";
      ctx.textAlign = "center";
      ctx.fillText("VIDEO STREAM DISCONNECTED", canvas.width / 2, canvas.height / 2);
    }
  };

  const drawFrame = (base64Image) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    const img = new Image();
    img.src = base64Image;
    img.onload = () => {
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    };
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-white font-sans">Live CCTV Monitoring</h1>
        <p className="text-gray-400 mt-1">Select camera node to run real-time YOLOv11 protective gear evaluations</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Stream viewer Column */}
        <div className="lg:col-span-2 space-y-4">
          <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
            <div className="flex flex-col sm:flex-row gap-4 justify-between items-start sm:items-center mb-6">
              <div className="flex items-center gap-4 w-full sm:w-auto">
                <select
                  value={selectedCameraId}
                  disabled={running}
                  onChange={(e) => setSelectedCameraId(e.target.value)}
                  className="rounded-xl border border-gray-800 bg-[#0E1117] px-4 py-2.5 text-white outline-none focus:border-safeGreen/50 w-full sm:w-64"
                >
                  {cameras.map(cam => (
                    <option key={cam.id} value={cam.id}>{cam.name || cam.id}</option>
                  ))}
                </select>
              </div>

              <div className="flex gap-4 w-full sm:w-auto">
                {!running ? (
                  <button
                    onClick={startStream}
                    className="flex items-center justify-center gap-2 rounded-xl bg-safeGreen px-6 py-2.5 font-semibold text-darkBg hover:bg-[#00c864] transition w-full sm:w-auto"
                  >
                    <Play className="h-5 w-5 fill-current" /> Connect Live Feed
                  </button>
                ) : (
                  <button
                    onClick={stopStream}
                    className="flex items-center justify-center gap-2 rounded-xl bg-dangerRed px-6 py-2.5 font-semibold text-white hover:bg-red-600 transition w-full sm:w-auto"
                  >
                    <Square className="h-5 w-5 fill-current" /> Disconnect Stream
                  </button>
                )}
              </div>
            </div>

            {/* Video Canvas Container */}
            <div className="relative aspect-video w-full rounded-xl overflow-hidden bg-gray-950 border border-gray-900 flex items-center justify-center">
              <canvas
                ref={canvasRef}
                width={854}
                height={480}
                className="w-full h-full object-cover"
              />
              {!running && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-gray-950/90 text-gray-500">
                  <Video className="h-16 w-16 mb-4 animate-pulse text-gray-800" />
                  <span className="text-sm font-medium tracking-wider">CCTV FEED STANDBY</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Live Warning list Column */}
        <div className="space-y-6">
          {/* Active stats display */}
          <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400 mb-4">Feed Statistics</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center py-2 border-b border-gray-800">
                <span className="text-gray-400">Compliance score</span>
                <span className={`text-lg font-bold ${complianceSummary?.compliance_score >= 90 ? 'text-safeGreen' : 'text-warningOrange'}`}>
                  {complianceSummary ? `${complianceSummary.compliance_score}%` : "--"}
                </span>
              </div>
              <div className="flex justify-between items-center py-2 border-b border-gray-800">
                <span className="text-gray-400">Total detected</span>
                <span className="text-white font-bold">{complianceSummary ? complianceSummary.total_count : "--"}</span>
              </div>
              <div className="flex justify-between items-center py-2">
                <span className="text-gray-400">Safe compliance</span>
                <span className="text-safeGreen font-bold">{complianceSummary ? complianceSummary.safe_count : "--"}</span>
              </div>
            </div>
          </div>

          {/* Active Violations List */}
          <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md flex-1">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-gray-400 mb-4">Active Incidents</h3>
            
            {!running ? (
              <div className="text-center py-8 text-gray-600">
                <HelpCircle className="h-10 w-10 mx-auto mb-2 text-gray-800" />
                <span className="text-xs">Start CCTV feed to track violations</span>
              </div>
            ) : activeViolators.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-8 text-safeGreen">
                <ShieldCheck className="h-12 w-12 mb-2" />
                <span className="text-sm font-medium">100% PPE COMPLIANT</span>
              </div>
            ) : (
              <div className="space-y-4 max-h-[320px] overflow-y-auto pr-2">
                {activeViolators.map((violator, idx) => (
                  <div key={idx} className="rounded-lg bg-red-900/10 border-l-4 border-dangerRed p-4 border border-gray-800">
                    <div className="flex justify-between items-center">
                      <span className="font-bold text-white text-sm">{violator.worker_id}</span>
                      <span className="text-xs font-bold text-dangerRed uppercase">{violator.status}</span>
                    </div>
                    <div className="mt-2 text-xs text-red-300 font-semibold">
                      Missing: {violator.missing.join(", ")}
                    </div>
                    <div className="mt-1 text-[10px] text-gray-500">
                      Zone ID: {violator.zone_id}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default LiveCCTV;
