import { useState, useCallback, useRef } from "react";
import { musicApi } from "@/lib/api";
import toast from "react-hot-toast";

export type GenerateStatus = "idle" | "pending" | "processing" | "completed" | "failed";

export interface Track {
  id: string;
  title: string;
  prompt: string;
  audio_url: string;
  waveform_data: number[];
  duration_seconds: number;
  plays: number;
  like_count: number;
  is_liked: boolean;
}

export function useGenerate() {
  const [status, setStatus]     = useState<GenerateStatus>("idle");
  const [progress, setProgress] = useState(0);
  const [track, setTrack]       = useState<Track | null>(null);
  const [error, setError]       = useState<string | null>(null);
  const pollRef                 = useRef<NodeJS.Timeout | null>(null);

  const generate = useCallback(
    async (prompt: string, duration = 30, temperature = 1.0) => {
      setStatus("pending");
      setProgress(0);
      setTrack(null);
      setError(null);

      try {
        const { data: job } = await musicApi.generate({ prompt, duration, temperature });
        setStatus("processing");

        pollRef.current = setInterval(async () => {
          try {
            const { data } = await musicApi.pollStatus(job.id);

            if (data.status === "processing") {
              setProgress((p) => Math.min(p + 4, 90));
            } else if (data.status === "completed") {
              clearInterval(pollRef.current!);
              setProgress(100);
              setStatus("completed");
              setTrack(data.track);
              toast.success("Your track is ready!");
            } else if (data.status === "failed") {
              clearInterval(pollRef.current!);
              setStatus("failed");
              setError(data.error ?? "Generation failed");
              toast.error("Generation failed. Please try again.");
            }
          } catch {
            clearInterval(pollRef.current!);
            setStatus("failed");
          }
        }, 2500);
      } catch (err: unknown) {
        setStatus("failed");
        const msg = err instanceof Error ? err.message : "Unknown error";
        setError(msg);
        toast.error(msg);
      }
    },
    []
  );

  const reset = () => {
    if (pollRef.current) clearInterval(pollRef.current);
    setStatus("idle");
    setProgress(0);
    setTrack(null);
    setError(null);
  };

  return { generate, status, progress, track, error, reset };
}
