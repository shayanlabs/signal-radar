"use client";

import { useCallback, useSyncExternalStore } from "react";
import type { TrackStatus } from "./types";

const KEY = "signal-radar:tracking:v1";
const EVENT = "signal-radar:tracking";

type Tracking = Record<string, TrackStatus>;

function read(): string {
  try {
    return window.localStorage.getItem(KEY) ?? "{}";
  } catch {
    return "{}";
  }
}

function subscribe(callback: () => void): () => void {
  window.addEventListener(EVENT, callback);
  window.addEventListener("storage", callback);
  return () => {
    window.removeEventListener(EVENT, callback);
    window.removeEventListener("storage", callback);
  };
}

/** Saved, building and shipped ideas live in this browser only. Nothing is sent anywhere. */
export function useTracking() {
  const raw = useSyncExternalStore(subscribe, read, () => "{}");
  let tracking: Tracking = {};
  try {
    tracking = JSON.parse(raw) as Tracking;
  } catch {
    tracking = {};
  }

  const setStatus = useCallback((slug: string, status: TrackStatus | null) => {
    const next: Tracking = { ...(JSON.parse(read()) as Tracking) };
    if (status) next[slug] = status;
    else delete next[slug];
    try {
      window.localStorage.setItem(KEY, JSON.stringify(next));
    } catch {
      /* storage can be blocked; the page still works */
    }
    window.dispatchEvent(new Event(EVENT));
  }, []);

  return { tracking, setStatus };
}
