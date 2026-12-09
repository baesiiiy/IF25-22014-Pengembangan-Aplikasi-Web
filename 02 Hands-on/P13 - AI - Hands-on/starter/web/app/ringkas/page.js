"use client";

import { useEffect, useRef, useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Ringkas() {
  const [teks, setTeks] = useState("");
  const [memuat, setMemuat] = useState(false);
  const [detik, setDetik] = useState(0);
  const [galat, setGalat] = useState("");
  const [kategori, setKategori] = useState("");
  const [hasilEdit, setHasilEdit] = useState("");
  const kendali = useRef(null);

  useEffect(() => {
    if (!memuat) {
      setDetik(0);
      return;
    }
    const id = setInterval(() => setDetik((d) => d + 1), 1000);
    return () => clearInterval(id);
  }, [memuat]);

  const perkiraan = Math.max(2, Math.min(15, Math.ceil(teks.length / 400)));

  async function handleRingkas(e) {
    e.preventDefault();
    kendali.current = new AbortController();
    setMemuat(true);
    setGalat("");
    try {
      const res = await fetch(`${API_URL}/ringkas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teks }),
        signal: kendali.current.signal,
      });
      if (!res.ok) throw new Error(`Gagal (kode ${res.status})`);
      const data = await res.json();
      setKategori(data.kategori);
      setHasilEdit(data.poin.map((p) => `- ${p}`).join("\n"));
    } catch (err) {
      if (err.name === "AbortError") {
        setGalat("Permintaan ringkasan dibatalkan.");
      } else {
        setGalat(`Gagal meringkas (${err.message}). Coba lagi.`);
      }
    } finally {
      setMemuat(false);
    }
  }

  function handleBatalkan() {
    if (kendali.current) {
      kendali.current.abort();
    }
  }

  return (
    <main style={{ maxWidth: 680, margin: "2rem auto", padding: "0 1rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>Ringkas pengumuman</h1>

      <form onSubmit={handleRingkas}>
        <label htmlFor="teks-pengumuman" style={{ display: "block", fontWeight: 600, marginBottom: 6 }}>
          Teks Pengumuman ({teks.length} / 8.500 karakter, minimal 50)
        </label>
        <textarea
          id="teks-pengumuman"
          rows={7}
          value={teks}
          onChange={(e) => setTeks(e.target.value)}
          placeholder="Tempelkan teks pengumuman kampus minimal 50 karakter..."
          disabled={memuat}
          style={{ width: "100%", padding: 10, borderRadius: 6, border: "1px solid #cbd5e1", fontSize: 14 }}
        />

        <div style={{ display: "flex", gap: 10, marginTop: 12 }}>
          <button
            type="submit"
            disabled={memuat || teks.trim().length < 50}
            style={{ padding: "8px 16px", cursor: memuat ? "not-allowed" : "pointer" }}
          >
            {memuat ? "Meringkas..." : "Ringkas"}
          </button>

          {memuat && (
            <button
              type="button"
              onClick={handleBatalkan}
              style={{ padding: "8px 16px", backgroundColor: "#fee2e2", border: "1px solid #ef4444", borderRadius: 4, cursor: "pointer" }}
            >
              Batalkan
            </button>
          )}
        </div>
      </form>

      {memuat && (
        <p role="status" style={{ marginTop: 12, color: "#1d4ed8" }}>
          Sedang meringkas... Perkiraan waktu ±{perkiraan} detik (berjalan {detik} detik).
        </p>
      )}

      {galat && (
        <p role="alert" style={{ marginTop: 12, padding: 10, backgroundColor: "#fef2f2", color: "#b91c1c", border: "1px solid #fecaca", borderRadius: 6 }}>
          {galat}
        </p>
      )}

      {hasilEdit && (
        <section style={{ marginTop: 20, padding: 16, border: "1px solid #cbd5e1", borderRadius: 8, backgroundColor: "#f8fafc" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10, gap: 8, flexWrap: "wrap" }}>
            <span style={{ fontSize: 12, fontWeight: 700, padding: "4px 10px", borderRadius: 999, backgroundColor: "#fef3c7", color: "#92400e", border: "1px solid #f59e0b" }}>
              Dibuat AI, periksa sebelum dipakai
            </span>

            <label style={{ fontSize: 14 }}>
              Kategori:{" "}
              <select value={kategori} onChange={(e) => setKategori(e.target.value)}>
                <option value="akademik">akademik</option>
                <option value="kegiatan">kegiatan</option>
                <option value="beasiswa">beasiswa</option>
                <option value="lainnya">lainnya</option>
              </select>
            </label>
          </div>

          <label htmlFor="hasil-ringkasan" style={{ display: "block", fontSize: 13, color: "#475569", marginBottom: 6 }}>
            Hasil Ringkasan (dapat disunting langsung sebelum disimpan):
          </label>
          <textarea
            id="hasil-ringkasan"
            rows={5}
            value={hasilEdit}
            onChange={(e) => setHasilEdit(e.target.value)}
            style={{ width: "100%", padding: 10, borderRadius: 6, border: "1px solid #94a3b8", fontSize: 14 }}
          />
        </section>
      )}
    </main>
  );
}
