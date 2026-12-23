# Mystery Loop

Çizimli gizem hikâyelerini sırayla hazırlar. İlk hazır video, dosya özeti ve kanal denetiminden geçince yükleme için ayrılır. Video kimliği ve görünürlük doğrulanınca sıra ilerler. Videolar Actions çıktılarında, sıra ve yayın durumu `loop_queue.json` içinde tutulur.

## Otomatik yayın

Aktif iş akışı [`auto-publish.yml`](.github/workflows/auto-publish.yml). Zamanlar kontrol ve başlangıç hedefleridir. GitHub gecikmesi ve işleme süresi yayını geciktirebilir.

Günde iki yayın penceresi var. New York yaz saatine geçtiğinde Türkiye karşılıkları bir saat erkene gelir. +1 ertesi günü gösterir.

| New York saati | UTC | Türkiye |
| --- | --- | --- |
| 12:00 kış | 17:00 | 20:00 |
| 19:00 kış | 00:00 +1 | 03:00 +1 |
| 12:00 yaz | 16:00 | 19:00 |
| 19:00 yaz | 23:00 | 02:00 +1 |

GitHub, New York saatiyle 06:23, 09:23, 12:23, 13:29, 16:23, 19:23 zamanlarında kontrol başlatır. Her yayın saatine iki ön kontrol ve bir gecikme kontrolü bağlıdır. Erkenden hazırlanan video gizli yüklenir ve YouTube'da hedef saate planlanır. Yalnızca doğrulanan yayın saati ve kanal bilgileri kayda geçtiğinde sıra ilerler. `published` listesinde `scheduled` planlamayı, `public` yükleme sırasında doğrulanmış herkese açık videoyu gösterir. İzlenme raporu doğrudan YouTube'da o anda herkese açık videoları sayar.

Gecikmiş iş, aynı yayın aralığında doğrudan paylaşım yapabilir. Eksik bir yayın için `recover_slot` alanına New York yerel saatinde `YYYY-MM-DD-HH` girilir ve `confirm_publish` seçilir. Telafi, yalnızca geçerli aralıkta hazır videoyu kullanır. Ek üretim başlatmaz. Boş telafi alanıyla onay vermek ayrı bir paylaşım başlatır.

## Kurulum

Python 3.11, Node.js 22, FFmpeg, DejaVu, librsvg ve g++ gerekir. Ayrıntılı kurulum adımları iş akışında bulunur. GitHub’da **Settings → Secrets and variables → Actions** altında aşağıdaki adları kullanın.

- Secrets — `OPENAI_API_KEY`, `YOUTUBE_CHANNEL_ID`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`
- Variables — `ML_PAUSED`

Hedef beş hazır videodur. Eksik kadar ve çalışma başına en çok iki video hazırlanır. Başarısız olanlar dâhil ayda en fazla 80 denemeye izin verilir. Bekleyen yükleme varken sıra ilerlemez. `ML_PAUSED=true` otomatik akışı durdurur.

Canlı akış `cinema/` kodunu kullanır. `cinema/setup.sh` gereken sistem araçlarını ve anlatıcı modelini kurar. `requirements-legacy.txt` yalnızca eski elle başlatılan hikâye denemeleri içindir. Test yüklemesi özeldir ve yine de kanala video ekler.

## Yerel kontrol

Ayrı bir Python ortamında proje kökünden çalıştırın. Testler yayın yapmaz. Canlı iş akışını deneme amacıyla başlatmayın.

```sh
python -m pip install -r requirements.txt
python -m unittest -v test_cases test_cinema test_daylight test_director test_loop test_upload test_clock
```

## Hata durumunda

Önce Actions özetini ve YouTube Studio’daki son videoları kontrol edin. `pending` varsa `youtube_upload_result.json` içindeki video kimliğini ve kanal görünürlüğünü Studio’da doğrulayın. Görünürlük kontrolü başarısızsa yalnızca mevcut videoyu inceleyin. Sırayı veya aylık deneme sayacını sıfırlamayın.

Sürüm geri alınacaksa ilgili kod değişikliğini ayrı bir PR ile geri alın. Yayın geçmişini ve sonradan eklenen kayıtları koruyun.
