# Bilge-embedding-1B: Türkçe Embedding Testi

TÜBİTAK BİLGEM'in 11 Aralık 2026'da yayınladığı **Bilge-embedding-1B** modelini, üç zorluk seviyesinde 10 test ve 66 örnekle kendi dizüstü bilgisayarımda denedim. Model 66 örneğin **55'inde** doğru cevabı açık bir farkla buldu.

> **Not:** Bu bağımsız, kişisel bir çalışmadır. TÜBİTAK BİLGEM ile bir bağlantısı yoktur. Model dosyaları bu repoda yer almaz; model [Hugging Face](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) üzerinden, kendi lisansıyla indirilir.

**English summary.** I tested TÜBİTAK BİLGEM's Turkish embedding model Bilge-embedding-1B on a consumer laptop (4 GB VRAM) with 66 hand-written examples across 10 tests. It passed 55/66 with a clear margin. It is strong at semantic retrieval, Turkish morphology, text written without Turkish characters, negation, and Turkish→English retrieval. It struggles with the sentiment direction of idioms, role reversal ("Ali gave to Ayşe" vs "Ayşe gave to Ali") and numbers ("2 days" vs "20 days").

![Test sonuçları özeti](results/ozet_seviyeler.png)

## İçindekiler

- [Kısa sonuç](#kısa-sonuç)
- [Test edilen model](#test-edilen-model)
- [Testler](#testler)
- [Öne çıkan bulgular](#öne-çıkan-bulgular)
- [Pratikte ne anlama geliyor?](#pratikte-ne-anlama-geliyor)
- [Sınırlamalar](#sınırlamalar)
- [Kendin çalıştır](#kendin-çalıştır)
- [Test ortamı](#test-ortamı)
- [Proje yapısı](#proje-yapısı)

## Kısa sonuç

| Sonuç | Örnek sayısı |
| --- | --- |
| Anlamlı geçiş (fark ≥ 0,05) | 55 / 66 (%83) |
| Sınırda geçiş (fark 0 ile 0,05 arası) | 4 |
| Kaldı | 7 |

- **Güçlü olduğu yerler:** soruya doğru paragrafı bulma, ek almış kelimeleri tanıma, Türkçe karakter kullanmadan yazılmış metni anlama, olumsuz cümleyi ayırt etme, Türkçe soruya İngilizce belge bulma.
- **Zorlandığı yerler:** deyimlerin duygusal yönü, cümlede kimin kime ne yaptığı, rakamları benzeyen sayılar.
- **Donanım:** 4 GB ekran kartında 2,56 GB bellek kullandı. 10 testin tamamı, model yükleme dahil 7,7 saniye sürdü.

Tüm testler ve tüm örneklerin skorları: [results/rapor.md](results/rapor.md) · Ham veri: [results/sonuclar.csv](results/sonuclar.csv)

## Test edilen model

Bilge-embedding-1B, Türkçe bir metni 2.048 sayıdan oluşan bir listeye (vektör, embedding) çeviren bir model. Anlamca yakın metinlerin vektörleri de birbirine yakın çıkar. Böylece "Bilgisayarım ısınıyor" sorusu, "fan temizliği sıcaklığı düşürür" cümlesini ortak kelime olmadan bulabilir.

Bu model sohbet etmez ve soru cevaplamaz. Asıl işi anlamsal arama, benzer metinleri gruplama ve RAG sistemlerinde (bir asistanın cevap vermeden önce ilgili belgeleri bulması) doğru belgeyi bulmaktır.

| Özellik | Değer |
| --- | --- |
| Geliştiren | TÜBİTAK BİLGEM |
| Yayın tarihi | 11 Aralık 2026 |
| Boyut | ~1,3 milyar parametre, ~2,5 GB |
| Vektör uzunluğu | 2.048 |
| En uzun girdi | 8.192 token |
| Lisans | Bilge Community License (Apache 2.0 tabanlı, ek şartlı) |

## Testler

Her örnekte modelin **doğru seçeneği yanlış olandan daha yakın bulup bulmadığına** bakılır. Üç soru kalıbı var:

1. **Arama:** Bir soru ve birden çok belge var. Doğru belge 1. sırada mı?
2. **Üçlü karşılaştırma:** Bir çapa cümle, aynı anlama gelen bir cümle ve bir tuzak cümle var. Aynı anlama gelen cümle tuzaktan daha yakın mı?
3. **Kelime aileleri:** Aynı kökten gelen kelimeler (ev, evlerimizden, evdekiler) birbirine diğer kelimelerden daha yakın mı?

| Seviye | Test | Ne soruyor? | Örnek |
| --- | --- | --- | --- |
| Orta | O1 Soru → belge | Kelimeleri örtüşmese de soruya doğru paragrafı buluyor mu? | 10 |
| Orta | O2 Anlamdaş cümle | "Toplantı yarına ertelendi" ile "Görüşme bir gün sonraya alındı" yakın mı? | 5 |
| Zor | Z1 Ek alan kelimeler | "ev" ile "evlerimizden" aynı ailede mi? | 15 |
| Zor | Z2 Aksansız yazım | "Güzel bir gün" ile "Guzel bir gun" aynı mı? | 5 |
| Zor | Z3 Deyimler | "Ağzı kulaklarına vardı" = "çok mutlu oldu" mu? | 5 |
| Çok Zor | C1 Olumsuzlama | "Açıktır" ile "kapalıdır" ayrılıyor mu? | 5 |
| Çok Zor | C2 Kim kime yaptı? | "Ali Ayşe'ye verdi" ile "Ayşe Ali'ye verdi" ayrılıyor mu? | 5 |
| Çok Zor | C3 Çok anlamlı kelimeler | "Çay demlemek" ile "çay kenarı" karışıyor mu? | 5 |
| Çok Zor | C4 Sayılar | "Yüzde 4" ile "yüzde 40" ayrılıyor mu? | 5 |
| Çok Zor | C5 Türkçe → İngilizce | Türkçe soruya İngilizce belge bulunuyor mu? | 6 |

**Geçme ölçütü.** Her örnekte **fark** = doğru seçeneğin benzerlik skoru − en güçlü yanlış seçeneğin skoru.

- **Anlamlı geçiş:** fark ≥ 0,05. Model doğru seçeneği açık bir farkla seçmiş.
- **Sınırda:** 0 < fark < 0,05. Doğru seçenek kazanmış ama fark gürültü olabilecek kadar küçük.
- **Kaldı:** fark ≤ 0. Yanlış seçenek daha yakın bulunmuş.

Seviyeleri testten önce ben belirledim: Orta = bir embedding modelinin temel işi, Zor = Türkçeye özgü güçlükler, Çok Zor = embedding modellerinin genel olarak bilinen zayıf noktaları.

## Öne çıkan bulgular

Skorlar kosinüs benzerliğidir: 1'e yakınsa anlamca çok yakın, 0'a yakınsa ilgisiz.

### Güçlü yönler

| Ne gösteriyor | Örnek | Doğru seçenek | Yanlış seçenek |
| --- | --- | --- | --- |
| Kelime değil anlam eşleşiyor | "Ev sahibine parayı hangi tarihte yatırmam gerekiyor?" → kira ödemesi belgesi | 0,45 | 0,15 |
| Eklemeli yapı | "ev" ↔ "evlerimizden" / farklı kökten kelimeler | 0,86 | 0,41–0,65 |
| Aksansız yazım | "Çocuğun öğretmeni bugün okula gelmedi" ↔ "Cocugun ogretmeni bugun okula gelmedi" | 0,82 | 0,29 |
| Çok anlamlı kelime | "Dilimi yaktığım için çorba içemedim" ↔ "Ağzım yandığı için…" / "Dil öğrenmek için…" | 0,90 | 0,41 |
| Olumsuzlama | "Mağaza pazar günleri açıktır" ↔ "Dükkân pazar günü hizmet veriyor" / "…kapalıdır" | 0,87 | 0,74 |
| Diller arası | "Şifremi unuttum, nasıl yenileyebilirim?" → İngilizce şifre sıfırlama belgesi | 0,63 | 0,14 |

İlginç bir ayrıntı: "denizcilerimizin" kelimesi deniz ailesinin en uzak üyesi oldu. Bu doğru bir davranış, çünkü "-ci" eki yeni bir kavram (gemici) üretiyor, "-den" eki ise üretmiyor.

### Zayıf yönler

**Deyimlerde duygunun yönü.** Beş deyim örneğinin üçünde model, deyimi zıt duygudaki ya da kelimesi kelimesine yorumlanmış cümleye daha yakın buldu.

| Deyimli cümle | Doğru anlam | Skor | Tuzak | Skor |
| --- | --- | --- | --- | --- |
| Patronun açıklamasını duyunca yüreğine su serpildi. | …rahatladı. | 0,78 | …çok endişelendi. | **0,91** |
| Terfi haberini alınca ayakları yerden kesildi. | …çok sevindi. | 0,67 | …çok üzüldü. | **0,78** |
| Yeni işe başlayınca ağzı kulaklarına vardı. | …çok mutlu oldu. | 0,79 | …kulağına bir ağrı girdi. | **0,80** |

Embedding modelleri genelde bir cümlenin **konusunu** iyi, **yönünü** (olumlu mu, olumsuz mu) zayıf yakalar. "Sevindi" ile "üzüldü" aynı konu bölgesine düşer.

**Kim kime yaptı?** Model, özne ile nesnenin yer değiştirdiği cümleleri pratikte ayırt edemedi. Beş örneğin hepsinde skorlar 0,87–0,98 aralığında sıkıştı ve farklar 0,02'yi geçmedi. "Ali Ayşe'ye kitabı verdi" cümlesi, anlamı tersine çeviren "Ayşe Ali'ye kitabı verdi" ile 0,95 aldı. Aynı anlama gelen "Kitabı Ayşe'ye Ali verdi" ise 0,94'te kaldı. Model cümleyi bir kelime torbası gibi temsil ediyor; rolü belirleyen ekler (-e, -i) vektöre zayıf yansıyor.

**Sayılar.** "Kargo 2 gün içinde teslim edilir" cümlesi "Gönderi iki günde elinize ulaşır" ile 0,84, "Kargo 20 gün içinde teslim edilir" ile 0,85 aldı. "100 lira" ile "1000 lira" çiftinde de sonuç aynı. Model sayının değerinden çok yazılışına bakıyor.

## Pratikte ne anlama geliyor?

- **Türkçe belgelerde anlamsal arama ve RAG için kullanılabilir bir başlangıç.** Sıradan bir bilgisayarda çalışıyor, veriler dışarı çıkmıyor.
- **Sayı ve tarih önemliyse kelime aramasıyla birleştir.** Finans, hukuk ve lojistik belgelerinde hibrit arama (BM25 + embedding) ya da tarih ve tutar filtreleri kullan.
- **Zıt anlamlı belgeler de üst sıralara gelir.** Olumsuzlama testinde model doğru seçti, ama zıt cümleler yine 0,68–0,75 skor aldı. İlk sonuçları bir reranker ya da dil modeliyle kontrol et.
- **Tarafların önemli olduğu işlerde bu ayrımı embedding'e bırakma.** "A firması B'ye ödeme yapar" ile tersini ayırmak gerekiyorsa başka bir yöntem gerekir.
- **Eşiği göreve göre ayarla.** İlgisiz kelimeler bile 0,5 civarı skor alıyor. Soru-belge aramasında doğru eşleşmeler 0,4–0,7, cümle-cümle karşılaştırmada 0,65–0,98 aralığında çıktı.

## Sınırlamalar

Bu çalışma bir yön gösterir, bilimsel bir ölçüm değildir.

- **Örnek sayısı küçük.** Testlerin çoğunda 5 örnek var; 2/5 ile 3/5 arasındaki fark istatistiksel olarak anlamlı değil.
- **Testleri ve seviyeleri ben hazırladım.** Modelin zorlandığı yerler, benim "zor" dediğim yerlerle tam örtüşmedi.
- **Bir örnek adil değildi.** C3'te "Dün akşam çay demledik" örneğinin tuzağı ("Dün akşam çay kenarında yürüdük") çapayla üç kelime paylaşıyordu; diğer tuzaklar yalnızca çok anlamlı kelimeyi paylaşıyordu.
- **Karşılaştırma yok.** Aynı testler başka bir embedding modeliyle çalıştırılmadı; "diğer modellerden iyi ya da kötü" demek mümkün değil.
- **Tek ayar.** Model ekran kartında BF16 sayı formatıyla çalıştı. 0,05'in altındaki farklar başka bir donanımda tersine dönebileceği için "sınırda" sayıldı. Aynı makinede tekrar çalıştırıldığında bütün skorlar birebir aynı çıktı.

## Kendin çalıştır

**Gereksinimler:** Python 3.13 ile test edildi. NVIDIA ekran kartı isteğe bağlı (en az 4 GB bellek); yoksa model CPU'da, daha yavaş çalışır. Model için ~3 GB disk alanı gerekir.

### 1. Hugging Face erişimi

Model erişimi kısıtlıdır (gated):

1. [huggingface.co/BILGEM-AI/Bilge-embedding-1B](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) sayfasında lisans şartlarını kabul et.
2. **Settings → Access Tokens** bölümünden **Read** yetkili bir token oluştur.

### 2. Kurulum (Windows PowerShell)

```powershell
git clone https://github.com/FatihAltunel/bilge-embedding-1b-tr-test.git
cd bilge-embedding-1b-tr-test

py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1          # hata alırsan önce: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install --upgrade pip

# Önce PyTorch (NVIDIA ekran kartı için CUDA 12.6 sürümü):
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
# Ekran kartı yoksa bunun yerine: pip install torch==2.14.1

pip install -r requirements.txt
hf auth login                          # token'ı yapıştır
```

Linux ve macOS'ta sanal ortamı `source .venv/bin/activate` ile etkinleştir.

### 3. Testleri çalıştır

```powershell
python bilge_test.py
```

İlk çalıştırmada model (~2,5 GB) Hugging Face önbelleğine indirilir. Sonuçlar `results/` klasörüne yazılır.

| Seçenek | Açıklama |
| --- | --- |
| `--model <ad veya klasör>` | Hugging Face model adı ya da yerel klasör (varsayılan `BILGEM-AI/Bilge-embedding-1B`) |
| `--offline` | İnternete çıkma, yalnızca indirilmiş dosyaları kullan |
| `--out <klasör>` | Çıktı klasörü (varsayılan `results`) |
| `--esik <sayı>` | Anlamlı geçiş eşiği (varsayılan `0.05`) |
| `--no-prompt` | Benzerlik testlerinde modelin hazır "sts" yönergesini kullanma |

> **trust_remote_code hakkında:** Model, Hugging Face deposundaki özel model kodunu (`modeling_llama_bidirect.py`) kullanır. Script bu yüzden `trust_remote_code=True` ile çalışır; bu ayar, o dosyadaki Python kodunun bilgisayarında çalışmasına izin verir. Resmi BILGEM-AI deposundan indirildiği sürece makul bir ayardır.

## Test ortamı

| | |
| --- | --- |
| Test tarihi | 11 Aralık 2026 |
| İşletim sistemi | Windows 11 |
| İşlemci / bellek | Intel Core i7-11800H, 16 GB RAM |
| Ekran kartı | NVIDIA, 4 GB bellek |
| Sayı formatı | BF16 (ekran kartında) |
| Python | 3.13 |
| Kütüphaneler | torch 2.14.1+cu126, sentence-transformers 6.3.0, transformers 5.27.0, huggingface_hub 2.7.0, numpy 2.5.5, matplotlib 3.11.2 |

## Proje yapısı

```
├── bilge_test.py        # testler, ölçüm, rapor ve grafikler (tek dosya)
├── requirements.txt
├── results/
│   ├── rapor.md         # tüm testler ve tüm örneklerin skorları
│   ├── sonuclar.csv     # ham sonuçlar (; ayraçlı, Excel'de açılır)
│   ├── ozet_seviyeler.png
│   └── isi_haritasi_*.png
└── LICENSE
```

Test cümleleri `bilge_test.py` içindeki `TESTS` listesinde durur. Yeni bir test eklemek için listeye bir öğe eklemek yeterli.

## Lisans

Bu repodaki kod, test cümleleri ve sonuçlar [MIT lisansı](LICENSE) ile paylaşılmıştır. Bilge-embedding-1B modeli bu lisansın kapsamında değildir; model, TÜBİTAK BİLGEM'in [Bilge Community License](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B) şartlarına tabidir.

## Kaynaklar

- [Bilge-embedding-1B model sayfası, Hugging Face](https://huggingface.co/BILGEM-AI/Bilge-embedding-1B)
- [Yeniçağ: TÜBİTAK'ın Türkçe dil modeli BİLGE 11 Aralık'ta erişime açılacak](https://www.yenicaggazetesi.com/tubitakin-turkce-dil-modeli-bilge-11-aralikta-erisime-acilacak-yerlilik-ayrintilari-netlesti-1096159h.htm)
- [ShiftDelete: TÜBİTAK BİLGE kullanıma sunuldu](https://shiftdelete.net/tubitak-bilge-kullanima-sunuldu-nasil-indirilir)
