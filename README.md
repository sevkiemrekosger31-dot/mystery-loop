# Mystery Loop

Gerçek ve belgeli gizemleri tek bir ışık huzmesiyle açan, tamamen kendi kodumuzla çizilen Shorts kanalı. Ücretli hiçbir servis kullanılmaz.

- **Yayın:** günde tek Short, New York 12:00 (Türkiye 20:00, yazın bir saat erken). Uzun film yok. Videolar önceden gizli yüklenir, YouTube saatinde açar. İş akışı: `.github/workflows/daily_shorts.yml`.
- **Stok:** `shorts/queue.json` sıradaki videolar, `python stock.py` kaç günlük kaldığını söyler.
- **Kayıtlar:** `.github/mysteryloop_uploads.json` yayın saatleri, `records/` yüklenen videolar. Aynı video iki kez çıkamaz.
- **Yeni video:** kurallar `GUIDE.md`, konular `SUBJECTS.md`.
- **Durdurma:** depo değişkeni `ML_PAUSED=true` bütün otomatik yayını durdurur.
- **Eski sistem:** `old/` klasöründe durur, artık çalışmaz.

GitHub secrets: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`, `YOUTUBE_CHANNEL_ID`.
