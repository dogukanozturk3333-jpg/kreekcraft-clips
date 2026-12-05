# GitHub Actions ile Shorts ve Reels

## 1. Dosya yapısı ve kanal ayarları

| Dosya | İçerik |
| --- | --- |
| `channels.yml` | Kanal durumları, İstanbul saatleri, kuyruklar, üretim komutları, metin şablonları, API ayarları ve secret adları |
| `.github/workflows/social-publisher.yml` | Yayın, özel test, pazartesi YouTube raporu ve çarşamba Instagram token bakımı |
| `automation/publisher.py` | Kuyruk seçimi, QA, kota, Git kayıtları, zamanlama ve rapor |
| `automation/social_api.py` | YouTube ve Instagram API çağrıları |
| `automation/oauth_youtube.py` | Yerelde bir kez çalıştırılan YouTube OAuth betiği |
| `automation/setup_render.sh` ve `automation/requirements*.txt` | Python, Kokoro ve render bağımlılıkları |
| `state/posted.json` | Kanal, platform, video anahtarı, SHA-256, durum, platform ID'si, zaman ve günlük durdurmalar |
| `state/weekly-views.json`, `docs/weekly-report.md` | Rapor başlangıç ölçümleri ve okunabilir haftalık özet |

İlk testte dört kanalın `enabled: false` ayarı kullanılabilir. Manuel `test`, tek bir kanal seçildiğinde otomatik yayın ayarından bağımsız çalışır. Gerçek yayına geçince ilgili kanalda ve platformda `enabled: true` kullanın. Örneğin Brain Warp Lab için `times: ["10:00", "11:00", "12:00"]`, `youtube.max_daily_uploads: 3` ve `youtube.mode: public` günlük üç slot açar. Kanal seviyesinde YouTube ve Instagram aynı saat listesini kullanır. `public` modunda haftanın her günü, slotu izleyen ilk uygun cron çalışması yayınlar. `scheduled` modunda YouTube gelecekteki slotu, `lead_minutes` kadar önceden `private + publishAt` ile planlar. `private` modu sürekli özel yükleme içindir. Instagram slot açıldıktan sonra işleme başlar.

`queues` listedeki sırayla taranır. Dosyada `items` dizisi bulunur. Her öğede sabit ve benzersiz `key`, `video` veya `video_path`, `status: "todo"`, `title`, `description` ve `tags` kullanın. `text` alanı açıklama olarak da kabul edilir. Video, kanalın `media_prefix` klasörü altında ve aynı depoda olmalı. Tam SHA URL'si veya depoya göre dosya yolu kullanılabilir. Eski kısa SHA'lar tam SHA'ya çözülür. `ig_done` veya `ig_id` olan öğe Instagram'da atlanır. Daha önce işlenmiş ve salt `todo` dışındaki statülere sahip kayıtlar korunur. `long_videos` dizisi taranmaz. Önceden yayımlanmış kampanyaların queue kayıtlarını yeniden `todo` yapmayın.

Üretici, uygun kuyruk öğesi kalınca çalışır. Yalnızca kuyruk kullanmak için kanalın `generator` bloğunu kaldırın. `command` kabuk komutu yerine argüman listesidir. `{seed}` ve `{output}` doldurulur. Örnekler:

| Format | Komut dizisinin karşılığı | QA |
| --- | --- | --- |
| Box Pop hediye | `python -I quiz/gift.py {seed} {output}` | short |
| Box Pop doğum ayı | `python -I quiz/birthmonth.py {seed} {output}` | short |
| Brain Warp Lab beyin gücü | `python -I channel2/brainpower.py {seed} {output}` | short |
| Brain Warp Lab emoji matematik | `python -I channel2/emojimath.py {seed} {output} --micro --xmas` | micro |
| Brain Warp Lab farklı emojiyi bul | `python -I channel2/oddone2.py {seed} {output} emoji --loop` | short |
| Brain Warp Lab illüzyon | `python -I channel2/illusion.py lilac {output}` | short |

`illusion.py` ilk argümanda sabit illüzyon türü alır. Tek türü üretici olarak ayarlarsanız aynı render tekrar üretilmeye çalışılabilir ve SHA-256 kontrolü eşleşeni engeller. Farklı illüzyonları önceden üretip yeni kuyruk anahtarlarıyla ekleyin. `--micro` veya mikro kuyruk adları otomatik `micro` QA seçer. Diğer öğeler için gerektiğinde açıkça `qa_kind: "micro"` yazın. Şablonlarda `{title}`, `{description}`, `{channel}`, `{key}`, `{seed}` kullanılabilir. Etiket alanı `{tags}` ile kuyruk/üretici etiket listesini açar.

## 2. YouTube OAuth

1. [Google Cloud Console](https://console.cloud.google.com/) üzerinden bir proje oluşturun. **APIs & Services → Library → YouTube Data API v3 → Enable** yolunu izleyin.
2. **Google Auth Platform → Branding** bölümünde uygulama adı ve destek e-postasını girin. **Audience** bölümünde kişisel/harici hesaplar için **External** seçin. İlk denemede hesabı **Test users** listesine ekleyin. **Data Access** bölümünde youtube.upload ve youtube.readonly kapsamlarını ekleyin.
3. **Clients → Create client → Desktop app** ile bir OAuth istemcisi oluşturun, JSON dosyasını bilgisayarınıza indirin. Bu dosyayı repo dışında saklayın. Yerelde şu komutları çalıştırın.

   ```bash
   python -m pip install -r automation/requirements.txt -r automation/requirements-auth.txt
   python automation/oauth_youtube.py /yerel/yol/oauth-client.json UCBTjlne2r4zjd9zkFuIPQ6g
   python automation/oauth_youtube.py /yerel/yol/oauth-client.json UC4jx0jZu365lmidlEBxr0pA
   ```

4. Açılan Google ekranında doğru kanal/Marka Hesabı kimliğini seçin. Betik `channels.list(mine=true)` sonucunda beklenen kanal ID'sini doğrular. Her çıktıyı yalnızca kendi GitHub Secret alanına girin. İstemci ID ve secret, JSON içindeki `installed.client_id` ve `installed.client_secret` alanlarından alınır.
5. Harici uygulama **Testing** durumundayken bu kapsamlarla verilen refresh token yedi günde sona erer. Sürekli kullanım için **Audience → Publishing status → Publish app / In production** yapın ve token'ları yeniden alın. Google'ın gösterdiği OAuth doğrulama ve kullanıcı sınırı koşulları geçerlidir. [Google OAuth token süreleri](https://developers.google.com/identity/protocols/oauth2#expiration)

Varsayılan kota Google'ın güncel modelinde proje başına günde **100 `videos.insert` çağrısı** ve diğer uçlar için ortak **10.000 birim** olarak belgeleniyor. Azure veya başka bir hizmet gerekmez. Cloud Console kendi projeniz için yetkili kaynaktır. Eski 1.600 birimlik ortak bütçeyi ayrıca uygulamak istiyorsanız `units_per_insert: 1600`, `daily_units: 10000`, `upload_daily_limit: 6` ve `reserved_units: 200` bırakıldığında **6 × 1.600 = 9.600** yükleme birimi ayrılır. Aynı Cloud projesini kullanan kanallar aynı `quota_group` değerini paylaşmalı. Harici uygulamaların harcadığı kotayı yerel defter saymaz ve API kota hatasında kanal durur. Kota günü Pasifik saatiyle, kanalın 3–6 yükleme sınırı İstanbul saatiyle hesaplanır. [Google kota tablosu](https://developers.google.com/youtube/data/determine_quota_cost)

## 3. Instagram ve Facebook Sayfası

### Facebook Login ile Instagram API

1. Instagram hesabını **Business** yapın. Meta Business Suite veya Facebook Sayfası ayarlarında **Linked accounts → Instagram** üzerinden doğru Facebook Sayfasına bağlayın. Giriş yapan Facebook kullanıcısına Sayfa ve Instagram için içerik yayımlama yetkisi verin.
2. [Meta App Dashboard](https://developers.facebook.com/apps/) üzerinden bir uygulama oluşturun ve **Instagram API with Facebook Login** kurulumunu seçin. Kendi hesaplarınızla deneme yaparken ilgili kullanıcıya uygulama rolü verin. Uygulama rolü dışındaki hesaplar için Meta'nın istediği **Live**, **App Review**, **Advanced Access** ve varsa işletme doğrulamasını tamamlayın.
3. [Graph API Explorer](https://developers.facebook.com/tools/explorer/) üzerinden kendi uygulamanızı seçin. Facebook kullanıcı token'ına `instagram_basic`, `instagram_content_publish`, `pages_show_list` ve `pages_read_engagement` izinlerini ekleyin. Bağlı varlıkların Business Manager üzerinden atanmasına göre Meta ek erişim isteyebilir.
4. Kısa kullanıcı token'ını yerelde Meta'nın `GET /oauth/access_token` uç noktasıyla uzun ömürlü kullanıcı token'ına çevirin. Parametreler `grant_type=fb_exchange_token`, `client_id` (Meta app ID), `client_secret` (Meta app secret) ve `fb_exchange_token` (kısa kullanıcı token'ı). Bu bilgileri terminal geçmişine, depoya veya Actions loguna yazmayın. [Meta token kılavuzu](https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived/)
5. Uzun ömürlü kullanıcı token'ıyla `GET /me/accounts?fields=id,name,access_token,instagram_business_account{id,username}` çağrısı yapın. Kullanıcı adı eşleşen Sayfanın `access_token` değerini `IG_*_TOKEN`, `instagram_business_account.id` değerini `IG_*_USER_ID` olarak saklayın. Sayfa ID'si ve Instagram hesap ID'si farklıdır.
6. `login: facebook` bırakın. Uzun ömürlü kullanıcı token'ından türetilen Sayfa token'ının haftalık bakım işi doğru Instagram hesabına erişimi kontrol eder. `ig_refresh_token` uç noktası bu token türüne uygulanmaz. İzin kaldırılır veya token iptal edilirse 3–5. adımlarla yenisini alın.

### Haftalık otomatik token yenileme

Meta'nın otomatik `ig_refresh_token` ucu için **Instagram API with Instagram Login** kullanılır. Bu modda `instagram_business_basic` ve `instagram_business_content_publish` yetkileri geçerlidir. Meta Dashboard'da Instagram Business Login kurulumunu, kayıtlı HTTPS redirect URI'sini ve hesabın yetkilendirmesini tamamlayın. Yetkilendirme kodunu `POST https://api.instagram.com/oauth/access_token` ile kısa token'a çevirin. Ardından `GET https://graph.instagram.com/access_token` üzerinden `grant_type=ig_exchange_token`, Instagram app secret ve kısa token ile uzun token alın. Bu modun Instagram hesap ID'sini ve uzun token'ını Secret alanlarına yazıp `login: instagram` yapın. [Meta Instagram Business Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login)

Uzun token yenileme anında geçerli ve en az 24 saatlik olmalı. Çarşamba işi hesabı doğrular, token'ı yeniler, yeni token'ı yine doğrular ve şifreli şekilde aynı repo secret'ını günceller. Bunun için bir **fine-grained GitHub PAT** oluşturup yalnızca bu depoya **Secrets: Read and write** erişimi verin. PAT'ı kanalın `rotation_secret` alanındaki Secret'a koyun. PAT'ın süresi dolmadan yenileyin. Instagram Login'e geçerken eski Facebook Login token ve Instagram ID'sini birlikte değiştirin. [GitHub Secrets REST API](https://docs.github.com/en/rest/actions/secrets)

Instagram, videoyu `raw.githubusercontent.com/<repo>/<tam-SHA>/<dosya>` URL'sinden indirir. Yeni render edilen Reels dosyası ilgili kanalın `actions-media/` klasörüne commit edilir ve public depoda görülebilir. Önceden commit edilmiş kuyruk videosunda mevcut SHA kullanılır. Günlük yeni medya commit'leri repo boyutunu artırır. Önceden üretilen videolarla çalışan kuyruk yeni medya commit'i gerektirmez. Yüklemede `media_type=REELS`, `FINISHED` sonra `media_publish` kullanılır. [Meta yayın dokümanı](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

## 4. GitHub Secrets ve Actions

Depoda **Settings → Secrets and variables → Actions → New repository secret** yolunu izleyin.

| Secret | Değer |
| --- | --- |
| `YT_CLIENT_ID` | Google OAuth Desktop client ID |
| `YT_CLIENT_SECRET` | Google OAuth Desktop client secret |
| `YT_BWL_REFRESH_TOKEN` | Brain Warp Lab refresh token |
| `YT_BOXPOP_REFRESH_TOKEN` | Box Pop Quiz refresh token |
| `YT_ZEIPAN_REFRESH_TOKEN` | Zeipan eklendiğinde alınacak ayrı refresh token |
| `YT_FLAGQUEST_REFRESH_TOKEN` | Flag Quest eklendiğinde alınacak ayrı refresh token |
| `IG_BWL_TOKEN`, `IG_BWL_USER_ID` | @brainwarplab token ve hesap ID'si |
| `IG_BOXPOP_TOKEN`, `IG_BOXPOP_USER_ID` | @boxpopquiz token ve hesap ID'si |
| `IG_BWL_SECRETS_WRITER`, `IG_BOXPOP_SECRETS_WRITER` | Yalnızca Instagram Login ile otomatik yenileme kullanıldığında fine-grained PAT |

Actions'ı etkinleştirin. Hedef dal varsayılan dal olmalı. İşin `GITHUB_TOKEN` ile defter ve raporu aynı dala yazabilmesi gerekir. Dal koruması doğrudan GitHub Actions push'unu engelliyorsa workflow ilk yayın rezervasyonunda durur. Branch protection ve repo kurallarını kontrol edin. Matrix kanalları birbirinin hatasıyla iptal olmaz. Bir seferde tek matrix işi ve tek yayın workflow'u çalışır.

Standart GitHub-hosted runner public repoda ücretsizdir. GitHub cron gecikebilir ve public repoda 60 gün etkinlik olmazsa durabilir. İş akışı İstanbul saatine göre 15 dakikada bir kontrol eder. Public yayın slotu varsayılan olarak 90 dakika içinde yakalanabilir. YouTube'un planlamalı modu API'ye gelecekteki saati verir. [GitHub cron koşulları](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

Render yolunda Actions, FFmpeg, Inter, Noto Color Emoji, Fontconfig, espeak-ng ve libsndfile kurar. `automation/setup_render.sh`, Kokoro ONNX modelini ve ses bankasını `KOKORO_DIR` altına indirir. `actions/cache` bu klasörü ve setup-python pip önbelleğini yeniden kullanır. İlk render indirme nedeniyle daha uzun sürebilir. Kuyruk yolunda FFmpeg ve Pillow ile QA yapılır, render paketi ve model indirme atlanır.

## 5. İlk özel test ve yayın açılışı

1. Önce Brain Warp Lab'ın üç YouTube secret'ını ekleyin. `channels.yml` içindeki kanal ayarlarını ilk denemede kapalı bırakın. **Actions → Shorts and Reels Publisher → Run workflow** yoluyla varsayılan dalı seçin. `operation=test`, `channel=bwl`, `test_source=generator` girin. Bu işlem yalnızca bir özel YouTube videosu dener. Kuyruk kullanacaksanız `test_source=queue` seçin. Mevcut Box Pop kuyruğunda tam `todo` durumunda Short bulunmadığı için Box Pop testinde `generator` kullanın.
2. Actions'ta QA sonucunu ve defterde `status: posted`, `mode: private` ve `video_id` alanlarını doğrulayın. YouTube Studio'da aynı ID'ye ait video **Private** görünmeli. Özel testte kullanılan anahtar ileride otomatik yayın adaylarından çıkarılır.
3. Aynı kanala yazan vidIQ, Zapier veya Metricool akışlarını ve taslaklarını kontrol edin. Kalan dış yayınları kayıtlarda işaretleyin ve çakışan otomatik yükleyicileri durdurun. Yükleyici geçmiş kuyruk statülerine, mevcut yükleme listelerine, kararlı medya işaretine ve SHA-256'ya bakar. Dışarıda yeniden kodlanıp farklı metinle yüklenmiş eski bir videonun aynı kaynak olduğunu platform API'leri her zaman göstermez.
4. Yalnızca doğruladığınız kanalın `enabled` ayarını açın, YouTube için `public` veya `scheduled` seçin. Meta bağlantısı hazırsa aynı kanalda Instagram'ı ayrıca açın. Box Pop için ayrı bir özel test yapın. Zeipan ve Flag Quest için doğru YouTube kanal ID'si, ayrı token ve kendi `media_prefix` ile kaynakları tanımlayın.
5. Pazartesi İstanbul saatiyle 08:41'de haftalık rapor çalışır. `videos.list` toplam sayaç döndürür. İlk çalışma başlangıç ölçümü alır, iki ardışık pazartesi arasındaki değişim sonraki rapora girer. Kamuya açılan yeni videolar önceki ölçümden sonra yayımlandıysa toplamları haftaya dahil edilir. Sayaç düzeltmeleri negatif fark gösterebilir. Bu rapor pazartesi çalışmaları arasındaki farkı ölçer. Gün bazında kesin izlenme için YouTube Analytics API gerekir.

## 6. Hata ve tekrar davranışı

| Durum | Davranış |
| --- | --- |
| QA başarısız | `rejected` kaydedilir. Düzeltilmiş sürümü yeni bir kuyruk anahtarıyla ekleyin. |
| Kesin API hatası | `failed` yazılır. Aynı öğe aynı platforma o gün yeniden denenmez. |
| 403, 429 veya yükleme limiti | İlgili kanal iki platform için de İstanbul günü sonuna kadar durur. Diğer kanal işleri çalışmaya devam eder. |
| Yükleme sonucunun belirsiz kalması | Slot ve video önce Git'e `pending` olarak yazılır. Sonraki kontrolde API, kararlı işareti arar ve bulursa gerçek ID ile `posted` yazar. Eşleşme kesinleşene kadar aynı anahtar ve aynı dosya tekrar yüklenmez. |
| Meta container süresi doldu | `media_publish` çağrılmadan işlem süresi dolduysa kesin hata olarak kaydedilir. |

YouTube kararlı işaretini bir etikette, Instagram ise açıklamanın sonundaki kısa hashtag'de tutar. İşaretleri defter doğrulanmadan kaldırmayın. `pending` kaydını elle değiştirecekseniz önce YouTube Studio veya Instagram hesabında işlem sonucunu doğrulayın. Yayın kesinleşmişse gerçek ID ile `posted` olarak kapatın. Yüklemenin hiç oluşmadığı kesinleşirse `failed` olarak işaretleyin; video ertesi gün yeniden uygun olur.
