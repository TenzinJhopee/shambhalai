"use client";
import { useEffect, useState } from "react";
import { musicApi } from "@/lib/api";
import type { Track } from "@/lib/hooks/useGenerate";

export default function ExplorePage() {
  const [tracks, setTracks] = useState<Track[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    musicApi.explore()
      .then(({ data }) => setTracks(data.results ?? data))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div style={{ maxWidth: 1000, margin: "0 auto", padding: "60px 24px" }}>
      <h1 style={{ fontSize: 36, fontWeight: 700, marginBottom: 8 }}>Explore</h1>
      <p style={{ color: "rgba(167,139,250,0.6)", marginBottom: 32 }}>
        Sacred sounds from the community
      </p>
      {loading ? (
        <p style={{ color: "rgba(167,139,250,0.5)" }}>Loading...</p>
      ) : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 16 }}>
          {tracks.map((track) => (
            <div key={track.id} style={{
              padding: 20, borderRadius: 16, border: "1px solid rgba(167,139,250,0.15)",
              background: "rgba(255,255,255,0.03)",
            }}>
              <p style={{ fontWeight: 600, marginBottom: 4 }}>{track.title}</p>
              <p style={{ fontSize: 12, color: "rgba(167,139,250,0.6)", marginBottom: 12 }}>{track.prompt}</p>
              <audio controls src={track.audio_url} style={{ width: "100%" }} />
              <p style={{ fontSize: 11, color: "rgba(167,139,250,0.4)", marginTop: 8 }}>
                ▶ {track.plays.toLocaleString()} plays · ❤ {track.like_count}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
