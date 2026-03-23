import { useState, useEffect } from "react";

function FingerprintScanner() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [voterId, setVoterId] = useState("");
  const [fingerprint, setFingerprint] = useState([]);
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState('register'); // 'register' or 'verify'
  const [isVerified, setIsVerified] = useState(false);
  const [selectedParty, setSelectedParty] = useState("");
  const [voteCounts, setVoteCounts] = useState(null);
  const [message, setMessage] = useState("");

  const BACKEND_URL = "http://127.0.0.1:3000/api";
  const SCANNER_URL = "http://localhost:8000/SGIFPCapture";

  useEffect(() => {
    fetchVoteCounts();
  }, []);

  const fetchVoteCounts = async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/vote-counts/`);
      const data = await res.json();
      if (data.status === "success") {
        setVoteCounts(data);
      }
    } catch (error) {
      console.error("Error fetching vote counts:", error);
    }
  };

  const captureFingerprint = async () => {
    setLoading(true);
    const newFingerprint = [];
    const scans = mode === 'register' ? 3 : 1;

    for (let i = 0; i < scans; i++) {
      setMessage(`Waiting for scan ${i + 1}/${scans}...`);
      try {
        // Requesting ISO format explicitly via query parameters
        const url = `${SCANNER_URL}?Timeout=10000&Quality=60&templateFormat=ISO`;
        const res = await fetch(url);
        
        const data = await res.json();

        if (data.ErrorCode === 0) {
          newFingerprint.push(data.TemplateBase64);
          setMessage(`Scan ${i + 1} successful ✅`);
        } else {
          setMessage(`Scan failed ❌ (Error: ${data.ErrorCode})`);
          setLoading(false);
          return;
        }
      } catch (error) {
        console.error(error);
        setMessage("Error connecting to scanner service. Is it running?");
        setLoading(false);
        return;
      }
    }
    setFingerprint(newFingerprint);
    setLoading(false);
  };

  const handleRegister = async () => {
    if (!username || !password || fingerprint.length !== 3) {
      setMessage("Username, password, and 3 scans are required for registration.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/register/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username,
          password,
          voter_id: voterId,
          templates: fingerprint,
        }),
      });
      const data = await res.json();
      setMessage(data.message || data.status);
    } catch (error) {
        setMessage("Registration failed. Check server connection.");
    }
    setLoading(false);
  };

  const handleVerify = async () => {
    if (!username || fingerprint.length === 0) {
      setMessage("Username and at least one scan are required for verification.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/verify/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username,
          template: fingerprint[0],
        }),
      });
      const data = await res.json();
      if (data.status === "MATCH") {
        setIsVerified(true);
        setMessage(`Verified as ${username}! You can now cast your vote.`);
      } else {
        setIsVerified(false);
        setMessage("Fingerprint does not match ❌");
      }
    } catch (error) {
      setMessage("Verification failed.");
    }
    setLoading(false);
  };

  const castVote = async () => {
    if (!isVerified || !selectedParty) {
      setMessage("Please verify your identity and select a party first.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/vote/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username,
          party: selectedParty,
        }),
      });
      const data = await res.json();
      if (data.status === "success") {
        setMessage("Vote recorded successfully! Thank you for voting.");
        setIsVerified(false); // Reset for next person
        fetchVoteCounts(); // Update live results
      } else {
        setMessage(`Vote failed: ${data.message}`);
      }
    } catch (error) {
      setMessage("Error casting vote.");
    }
    setLoading(false);
  };

  return (
    <div style={{ maxWidth: "500px", margin: "50px auto", padding: "20px", border: "1px solid #ccc", borderRadius: "10px", textAlign: "center", fontFamily: "sans-serif" }}>
      <h2>Biometric Voting System</h2>
      
      <div style={{ marginBottom: "20px" }}>
        <button onClick={() => { setMode('register'); setIsVerified(false); setMessage(""); }} disabled={mode === 'register'} style={{ marginRight: "10px" }}>
          Registration Mode
        </button>
        <button onClick={() => { setMode('verify'); setIsVerified(false); setMessage(""); }} disabled={mode === 'verify'}>
          Voting Mode
        </button>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: "10px", marginBottom: "20px" }}>
        <input type="text" placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        {mode === 'register' && <input type="text" placeholder="Voter ID" value={voterId} onChange={(e) => setVoterId(e.target.value)} />}
      </div>

      <div style={{ border: "1px dashed #666", padding: "15px", marginBottom: "20px" }}>
        <button onClick={captureFingerprint} disabled={loading} style={{ padding: "10px 20px" }}>
          {loading ? "Scanning..." : "Capture Fingerprint"}
        </button>
        <p style={{ fontSize: "0.9em", color: "#444" }}>
          Scans: {fingerprint.length} {mode === 'register' ? "/ 3" : "/ 1"}
        </p>
      </div>

      <div style={{ marginBottom: "20px" }}>
        {mode === 'register' ? (
          <button onClick={handleRegister} disabled={loading || fingerprint.length < 3} style={{ background: "#4CAF50", color: "white", padding: "10px 20px", border: "none", borderRadius: "5px" }}>
            Register Account
          </button>
        ) : (
          <button onClick={handleVerify} disabled={loading || fingerprint.length === 0} style={{ background: "#2196F3", color: "white", padding: "10px 20px", border: "none", borderRadius: "5px" }}>
            Verify Identity
          </button>
        )}
      </div>

      {isVerified && mode === 'verify' && (
        <div style={{ background: "#f9f9f9", padding: "15px", borderRadius: "8px", border: "1px solid #2196F3" }}>
          <h3>Select Party</h3>
          <div style={{ display: "flex", justifyContent: "space-around", marginBottom: "15px" }}>
            {['party_a', 'party_b', 'party_c'].map(p => (
              <label key={p} style={{ cursor: "pointer" }}>
                <input type="radio" name="party" value={p} checked={selectedParty === p} onChange={(e) => setSelectedParty(e.target.value)} />
                {p.replace('_', ' ').toUpperCase()}
              </label>
            ))}
          </div>
          <button onClick={castVote} disabled={loading || !selectedParty} style={{ background: "#f44336", color: "white", padding: "10px 20px", border: "none", borderRadius: "5px", width: "100%" }}>
            Cast Vote
          </button>
        </div>
      )}

      {message && <p style={{ color: message.includes("✅") || message.includes("success") || message.includes("Verified") ? "green" : "red", fontWeight: "bold" }}>{message}</p>}

      <hr />
      
      {voteCounts && (
        <div style={{ textAlign: "left", fontSize: "0.9em" }}>
          <h4>Live Results (Total: {voteCounts.total_votes})</h4>
          {Object.entries(voteCounts.party_counts).map(([party, count]) => (
            <div key={party} style={{ display: "flex", justifyContent: "space-between" }}>
              <span>{party.replace('_', ' ').toUpperCase()}:</span>
              <span>{count}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default FingerprintScanner;
