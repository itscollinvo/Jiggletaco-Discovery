"use client";
import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";

function DiscoveryDashboard() {
  const searchParams = useSearchParams();
  const [token, setToken] = useState<string | null>(null);
  const [url, setUrl] = useState("");
  const [tracks, setTracks] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const accessToken = searchParams.get("access_token");
    if (accessToken) {
      setToken(accessToken);
      window.history.replaceState({}, document.title, "/");
    }
  }, [searchParams]);

  const handleLogin = () => window.location.href = "http://127.0.0.1:8000/login";

  const getRecs = async () => {
    setLoading(true);
    const res = await fetch("http://127.0.0.1:8000/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ playlist_url: url, access_token: token }),
    });
    const data = await res.json();
    setTracks(data.recommendations || []);
    setLoading(false);
  };

  const saveToSpotify = async () => {
    const ids = tracks.map(t => t.track_id);
    await fetch("http://127.0.0.1:8000/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ access_token: token, track_ids: ids }),
    });
    alert("Discovery Playlist Created!");
  };

  return (
    <div className="min-h-screen bg-black text-white p-10 flex flex-col items-center">
      <h1 className="text-5xl font-bold text-green-500 mb-10">Discovery Engine</h1>
      
      {!token ? (
        <button onClick={handleLogin} className="bg-green-600 px-8 py-4 rounded-full text-xl font-bold">
          Connect with Spotify
        </button>
      ) : (
        <div className="w-full max-w-xl space-y-6">
          <input 
            className="w-full p-4 rounded bg-gray-900 border border-gray-700 text-white" 
            placeholder="Paste Spotify Playlist Link..."
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />
          <button onClick={getRecs} className="w-full bg-blue-600 p-4 rounded font-bold">
            {loading ? "Discovering..." : "Find New Music"}
          </button>
          
          {tracks.length > 0 && (
            <div className="mt-10 bg-gray-900 p-6 rounded-lg shadow-xl">
              <h2 className="text-2xl mb-4 border-b border-gray-700 pb-2">Recommended for You</h2>
              <div className="space-y-3">
                {tracks.map((t) => (
                  <div key={t.track_id} className="text-gray-300">
                    <span className="font-bold text-white">{t.track_name}</span> — {t.artists}
                  </div>
                ))}
              </div>
              <button onClick={saveToSpotify} className="mt-8 w-full bg-green-500 p-4 rounded font-bold">
                Save to My Library
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<div className="bg-black min-h-screen text-white p-10">Loading...</div>}>
      <DiscoveryDashboard />
    </Suspense>
  );
}