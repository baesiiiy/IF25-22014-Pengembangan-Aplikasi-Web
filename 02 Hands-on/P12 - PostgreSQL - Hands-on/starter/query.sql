-- 1.2 Tambahkan diri sendiri ke tabel mahasiswa dan ambil 3 matkul semester 3 ke krs
INSERT INTO mahasiswa (nim, nama)
VALUES ('124140045', 'Bethsy Sabrina')
ON CONFLICT (nim) DO NOTHING;

INSERT INTO krs (mahasiswa_id, matkul_id, semester)
SELECT m.id, mk.id, 3
FROM mahasiswa m
JOIN matkul mk ON mk.kode IN ('IF25-22014', 'IF25-22017', 'IF25-21012')
WHERE m.nim = '124140045'
ON CONFLICT DO NOTHING;

-- 1.3 Query KRS lengkap semester 3 dengan JOIN tiga tabel
SELECT m.nim, m.nama AS mahasiswa, mk.kode, mk.nama AS mata_kuliah, mk.sks, k.semester
FROM krs k
JOIN mahasiswa m ON m.id = k.mahasiswa_id
JOIN matkul mk ON mk.id = k.matkul_id
WHERE k.semester = 3
ORDER BY m.nama, mk.kode;