import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Save, Settings2, ShieldCheck, Mail, Phone, Info } from 'lucide-react';

const SystemSettings = () => {
  const [zones, setZones] = useState([]);
  const [settingsList, setSettingsList] = useState([]);
  const [smtpServer, setSmtpServer] = useState("");
  const [smtpPort, setSmtpPort] = useState("");
  const [smtpUser, setSmtpUser] = useState("");
  const [smtpPass, setSmtpPass] = useState("");
  const [slackWebhook, setSlackWebhook] = useState("");
  const [twilioSid, setTwilioSid] = useState("");
  
  const [loading, setLoading] = useState(true);
  const [savingRules, setSavingRules] = useState(false);
  const [savingCredentials, setSavingCredentials] = useState(false);

  useEffect(() => {
    fetchConfigs();
  }, []);

  const fetchConfigs = async () => {
    setLoading(true);
    try {
      // 1. Fetch Safety Zones
      const zonesRes = await axios.get("http://localhost:8000/api/zones");
      setZones(zonesRes.data);

      // 2. Fetch System Settings parameters
      const settingsRes = await axios.get("http://localhost:8000/api/settings");
      setSettingsList(settingsRes.data);
      
      // Parse specific fields
      settingsRes.data.forEach(s => {
        if (s.key === "SMTP_SERVER") setSmtpServer(s.value);
        if (s.key === "SMTP_PORT") setSmtpPort(s.value);
        if (s.key === "SMTP_USERNAME") setSmtpUser(s.value);
        if (s.key === "SMTP_PASSWORD") setSmtpPass(s.value);
        if (s.key === "SLACK_WEBHOOK_URL") setSlackWebhook(s.value);
        if (s.key === "TWILIO_ACCOUNT_SID") setTwilioSid(s.value);
      });
      
    } catch (err) {
      console.error("Failed to fetch settings from API:", err);
      // Fallback local mock states for offline dashboard presentation
      setZones([
        { id: "Zone_A", name: "Standard Factory Floor", mandatory_ppe: '["helmet", "vest"]', recommended_ppe: '["gloves"]' },
        { id: "Zone_B", name: "Heavy Machinery Area", mandatory_ppe: '["helmet", "vest", "gloves", "goggles"]', recommended_ppe: '["mask"]' },
        { id: "Zone_C", name: "Hazardous Zone", mandatory_ppe: '["helmet", "vest", "gloves", "goggles", "boots"]', recommended_ppe: '["mask", "face_shield"]' }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleZonePPEToggle = (zoneId, item, listType) => {
    setZones(prevZones => prevZones.map(zone => {
      if (zone.id === zoneId) {
        let currentList = [];
        try {
          currentList = JSON.parse(zone[listType]);
        } catch (e) {
          // If already string array
          if (Array.isArray(zone[listType])) {
            currentList = zone[listType];
          }
        }
        
        const newList = currentList.includes(item)
          ? currentList.filter(i => i !== item)
          : [...currentList, item];
          
        return {
          ...zone,
          [listType]: JSON.stringify(newList)
        };
      }
      return zone;
    }));
  };

  const saveZoneRules = async (zoneId) => {
    setSavingRules(true);
    const targetZone = zones.find(z => z.id === zoneId);
    if (!targetZone) return;
    
    try {
      let mand = [];
      let rec = [];
      try { mand = JSON.parse(targetZone.mandatory_ppe); } catch (e) { mand = targetZone.mandatory_ppe; }
      try { rec = JSON.parse(targetZone.recommended_ppe); } catch (e) { rec = targetZone.recommended_ppe; }

      await axios.put(`http://localhost:8000/api/zones/${zoneId}`, {
        mandatory_ppe: mand,
        recommended_ppe: rec
      });
      alert(`Safety rules updated successfully for ${zoneId}.`);
    } catch (err) {
      alert("Failed to save safety rules: " + (err.response?.data?.detail || err.message));
    } finally {
      setSavingRules(false);
    }
  };

  const saveCredentialsConfig = async (e) => {
    e.preventDefault();
    setSavingCredentials(true);
    try {
      await axios.post("http://localhost:8000/api/settings/batch", {
        settings: {
          "SMTP_SERVER": smtpServer,
          "SMTP_PORT": smtpPort,
          "SMTP_USERNAME": smtpUser,
          "SMTP_PASSWORD": smtpPass,
          "SLACK_WEBHOOK_URL": slackWebhook,
          "TWILIO_ACCOUNT_SID": twilioSid
        },
        description: "Administrative console credentials configuration change."
      });
      alert("Global credentials configurations updated successfully.");
    } catch (err) {
      alert("Failed to update credentials settings: " + (err.response?.data?.detail || err.message));
    } finally {
      setSavingCredentials(false);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold tracking-tight text-white font-sans">Configuration Panel</h1>
        <p className="text-gray-400 mt-1">Configure compliance rules and notify trigger credentials settings</p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
        {/* Safety Rules Panel */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md space-y-6">
          <h2 className="text-lg font-bold text-white mb-2 flex items-center gap-2">
            <Settings2 className="h-5 w-5 text-safeGreen" /> Rule Configurator by Zone
          </h2>
          <p className="text-xs text-gray-400">
            Define mandatory gear rules. Bounding boxes matched to camera nodes within these zones will flag compliance warnings.
          </p>

          {loading ? (
            <div className="text-center py-6 text-gray-500">Loading safety zones...</div>
          ) : (
            <div className="space-y-6">
              {zones.map((z) => {
                let mand = [];
                let rec = [];
                try { mand = JSON.parse(z.mandatory_ppe); } catch (e) { mand = Array.isArray(z.mandatory_ppe) ? z.mandatory_ppe : []; }
                try { rec = JSON.parse(z.recommended_ppe); } catch (e) { rec = Array.isArray(z.recommended_ppe) ? z.recommended_ppe : []; }

                return (
                  <div key={z.id} className="rounded-lg bg-[#0E1117] border border-gray-800 p-4 space-y-4">
                    <div className="flex justify-between items-center">
                      <div>
                        <h4 className="font-bold text-white text-sm">{z.name} ({z.id})</h4>
                        <p className="text-[11px] text-gray-500 mt-0.5">{z.description}</p>
                      </div>
                      <button
                        onClick={() => saveZoneRules(z.id)}
                        disabled={savingRules}
                        className="flex items-center gap-1.5 rounded-lg bg-safeGreen/10 border border-safeGreen/20 px-3 py-1 text-xs font-semibold text-safeGreen hover:bg-safeGreen/20 transition"
                      >
                        <Save className="h-3.5 w-3.5" /> Save Rules
                      </button>
                    </div>

                    {/* Gear options checklists */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <span className="block text-[11px] uppercase tracking-wider text-gray-400 font-semibold mb-2">Mandatory PPE</span>
                        <div className="space-y-1.5">
                          {["helmet", "vest", "gloves", "goggles", "boots", "face_shield", "mask"].map(item => (
                            <label key={item} className="flex items-center gap-2 text-xs text-gray-300 cursor-pointer">
                              <input
                                type="checkbox"
                                checked={mand.includes(item)}
                                onChange={() => handleZonePPEToggle(z.id, item, "mandatory_ppe")}
                                className="rounded border-gray-800 bg-[#0E1117] text-safeGreen focus:ring-0 cursor-pointer"
                              />
                              {item.toUpperCase()}
                            </label>
                          ))}
                        </div>
                      </div>

                      <div>
                        <span className="block text-[11px] uppercase tracking-wider text-gray-400 font-semibold mb-2">Recommended PPE</span>
                        <div className="space-y-1.5">
                          {["helmet", "vest", "gloves", "goggles", "boots", "face_shield", "mask"].map(item => (
                            <label key={item} className="flex items-center gap-2 text-xs text-gray-300 cursor-pointer">
                              <input
                                type="checkbox"
                                checked={rec.includes(item)}
                                onChange={() => handleZonePPEToggle(z.id, item, "recommended_ppe")}
                                className="rounded border-gray-800 bg-[#0E1117] text-safeGreen focus:ring-0 cursor-pointer"
                              />
                              {item.toUpperCase()}
                            </label>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Global credentials configuration */}
        <div className="rounded-xl border border-gray-800 bg-[#161B22] p-6 shadow-md">
          <h2 className="text-lg font-bold text-white mb-6 flex items-center gap-2">
            <Mail className="h-5 w-5 text-warningOrange" /> Notifier Credentials Config
          </h2>

          <form onSubmit={saveCredentialsConfig} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-gray-400 mb-2">SMTP Mail Server (TLS Host)</label>
              <input
                type="text"
                value={smtpServer}
                onChange={(e) => setSmtpServer(e.target.value)}
                placeholder="smtp.gmail.com"
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
              />
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="col-span-1">
                <label className="block text-xs font-semibold text-gray-400 mb-2">SMTP Port</label>
                <input
                  type="text"
                  value={smtpPort}
                  onChange={(e) => setSmtpPort(e.target.value)}
                  placeholder="587"
                  className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
                />
              </div>
              <div className="col-span-2">
                <label className="block text-xs font-semibold text-gray-400 mb-2">Sender Username (Email)</label>
                <input
                  type="text"
                  value={smtpUser}
                  onChange={(e) => setSmtpUser(e.target.value)}
                  placeholder="alerts@company.com"
                  className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 mb-2">Sender SMTP Password</label>
              <input
                type="password"
                value={smtpPass}
                onChange={(e) => setSmtpPass(e.target.value)}
                placeholder="••••••••••••"
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
              />
            </div>

            <hr className="border-gray-800 my-4" />

            <div>
              <label className="block text-xs font-semibold text-gray-400 mb-2">Slack Webhook URL</label>
              <input
                type="text"
                value={slackWebhook}
                onChange={(e) => setSlackWebhook(e.target.value)}
                placeholder="https://hooks.slack.com/services/..."
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-gray-400 mb-2">Twilio Account SID</label>
              <input
                type="text"
                value={twilioSid}
                onChange={(e) => setTwilioSid(e.target.value)}
                placeholder="AC..."
                className="w-full rounded-xl border border-gray-800 bg-[#0E1117] py-2.5 px-4 text-white outline-none focus:border-safeGreen/50 text-sm"
              />
            </div>

            <button
              type="submit"
              disabled={savingCredentials}
              className="w-full rounded-xl bg-warningOrange py-3 font-semibold text-darkBg hover:bg-orange-500 transition duration-200 mt-4 disabled:opacity-50 text-sm"
            >
              {savingCredentials ? "Saving credentials..." : "Save Notifier Credentials"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default SystemSettings;
