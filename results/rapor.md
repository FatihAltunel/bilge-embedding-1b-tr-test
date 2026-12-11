# Bilge-embedding-1B Test Raporu

- Tarih: 11.12.2026 15:18
- Cihaz: cuda (en yüksek GPU belleği: 2.56 GB)
- Hassasiyet: bfloat16
- Model klasörü: `C:\bilge-test\model`
- Benzerlik yönergesi (sts): açık
- Anlamlı fark eşiği: 0.05
- Toplam süre: 7.7 sn (model yükleme dahil)

## Nasıl okunur?

- **Kosinüs benzerliği**: iki metnin vektörlerinin ne kadar aynı yönü gösterdiği. 1'e yakınsa anlamca çok yakın, 0'a yakınsa ilgisiz.
- Skorlar yüzde ya da olasılık değildir. **Sıralama ve fark** önemlidir (0,50 'yüzde 50 doğru' demek değildir).
- **Fark** = doğru seçeneğin skoru − en güçlü yanlış seçeneğin skoru. Pozitifse model doğru seçmiştir.
- **✓ ANLAMLI**: fark ≥ 0.05. Model doğru seçeneği açık bir farkla seçmiş.
- **~ SINIRDA**: 0 < fark < 0.05. Doğru seçenek kazanmış ama fark o kadar küçük ki gürültü olabilir; hassasiyet, donanım ya da küçük bir kelime değişikliğiyle sonuç tersine dönebilir.
- **✗ KALDI**: fark ≤ 0. Yanlış seçenek daha yakın bulunmuş.
- Farklı testlerin skorlarını birbiriyle kıyaslama: soru-belge eşleştirmede (O1, C5) skorlar doğal olarak daha düşük çıkar, cümle-cümle benzerlikte daha yüksek.
- Örnek sayıları küçüktür (5-15). Sonuçlar bir **fikir** verir, bilimsel bir kıyas değildir.

## Özet

| Seviye | Test | Anlamlı | Sınırda | Kaldı | Şans |
|---|---|---|---|---|---|
| Orta | **O1** Soru → doğru belgeyi bulma | 10/10 (%100) | 0 | 0 | %10 |
| Orta | **O2** Aynı anlama gelen cümleyi tanıma | 5/5 (%100) | 0 | 0 | %50 |
| Zor | **Z1** Ağır ek alan kelimeler (eklemeli yapı) | 15/15 (%100) | 0 | 0 | yaklaşık %50 |
| Zor | **Z2** Türkçe karakter kullanmadan yazım | 5/5 (%100) | 0 | 0 | %50 |
| Zor | **Z3** Deyimler | 2/5 (%40) | 0 | 3 | %50 |
| Çok Zor | **C1** Olumsuzlama (değil / yok / -ma) | 5/5 (%100) | 0 | 0 | %50 |
| Çok Zor | **C2** Kim kime yaptı? (özne-nesne değişimi) | 0/5 (%0) | 4 | 1 | %50 |
| Çok Zor | **C3** Çok anlamlı kelimeler (çay, yüz, demir, dil, yaz) | 4/5 (%80) | 0 | 1 | %50 |
| Çok Zor | **C4** Sayılar (4 mü 40 mı?) | 3/5 (%60) | 0 | 2 | %50 |
| Çok Zor | **C5** Türkçe soru → İngilizce belge | 6/6 (%100) | 0 | 0 | yaklaşık %17 (6 belge) |
| **Toplam** | | **55/66 (%83)** | **4** | **7** | |

| Seviye | Anlamlı geçiş ortalaması | Sınırda dahil geçiş ortalaması |
|---|---|---|
| Orta | %100 | %100 |
| Zor | %80 | %80 |
| Çok Zor | %68 | %84 |

![Özet](ozet_seviyeler.png)

## Test detayları

### O1 · Orta · Soru → doğru belgeyi bulma

- **Ne ölçüyor:** Soruyla belge arasında kelime örtüşmesi az. 10 belge arasından doğru olanı bulabiliyor mu?
- **Geçme koşulu:** Doğru belge 1. sırada çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 10/10 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans %10

| # | Soru | Doğru belge | Doğru belge skoru | En yüksek yanlış skor | Fark | Sıra | Sonuç | Modelin seçtiği belge |
|---|---|---|---|---|---|---|---|---|
| 1 | Bilgisayarım aşırı ısınıyor, ne yapabilirim? | Dizüstü bilgisayarlarda fan temizliği ve termal macun yenil… | 0.479 | 0.226 | +0.253 | 1 | ✓ ANLAMLI |  |
| 2 | Ev sahibine parayı hangi tarihte yatırmam gerekiyor? | Kira bedeli, sözleşmede aksi belirtilmedikçe her ayın başın… | 0.450 | 0.152 | +0.298 | 1 | ✓ ANLAMLI |  |
| 3 | Üzüm bitkisinin yapraklarıyla hangi yemek yapılır? | Zeytinyağlı yaprak sarma yapmak için asma yaprakları haşlan… | 0.489 | 0.108 | +0.381 | 1 | ✓ ANLAMLI |  |
| 4 | Rezervasyonumun tarihini değiştirebilir miyim? | Uçak biletinde değişiklik yapmak istiyorsanız havayolu şirk… | 0.522 | 0.309 | +0.213 | 1 | ✓ ANLAMLI |  |
| 5 | Moralimi yükseltmek için günlük alışkanlıklarım ne olmalı? | Düzenli spor yapmak ve yeterli uyumak ruh halini olumlu etk… | 0.416 | 0.174 | +0.242 | 1 | ✓ ANLAMLI |  |
| 6 | Faiz kararı ve fiyat artışları hakkında son açıklama ne? | Merkez Bankası politika faizini sabit tutarak enflasyonla m… | 0.463 | 0.201 | +0.262 | 1 | ✓ ANLAMLI |  |
| 7 | Evcil hayvanımın kıllarının her yere dağılmasını nasıl önlerim? | Kedinizin tüy dökümünü azaltmak için düzenli tarama ve deng… | 0.494 | 0.180 | +0.315 | 1 | ✓ ANLAMLI |  |
| 8 | Osmanlı hangi yıl Konstantinopolis'e girdi? | Fatih Sultan Mehmet 1453'te İstanbul'u fethederek Bizans İm… | 0.469 | 0.126 | +0.343 | 1 | ✓ ANLAMLI |  |
| 9 | Kod yazarken tekrarlayan işlemleri kısaltmanın yolu var mı? | Python'da liste üreteçleri, döngüleri tek satırda yazmanızı… | 0.388 | 0.209 | +0.178 | 1 | ✓ ANLAMLI |  |
| 10 | Evimin çatısına kurduğum paneller elektriği nasıl üretir? | Güneş enerjisi panelleri, ışığı doğrudan elektriğe çeviren … | 0.540 | 0.189 | +0.350 | 1 | ✓ ANLAMLI |  |

![O1](isi_haritasi_O1.png)

### O2 · Orta · Aynı anlama gelen cümleyi tanıma

- **Ne ölçüyor:** Farklı kelimelerle söylenmiş aynı anlamdaki cümle, alakasız bir cümleden daha yakın çıkıyor mu?
- **Geçme koşulu:** Anlamdaş cümle (+), tuzak cümleden (−) daha yüksek benzerlik alırsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 5/5 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Toplantı yarına ertelendi. | Görüşme bir gün sonraya alındı. | Yemekhane bugün kapalı. | 0.657 | 0.462 | +0.196 | ✓ ANLAMLI |
| 2 | Çocuklar parkta top oynuyor. | Küçükler bahçede futbol oynuyor. | Bu ay elektrik faturası çok yüksek geldi. | 0.657 | 0.144 | +0.513 | ✓ ANLAMLI |
| 3 | Yeni telefonun bataryası gün boyu dayanıyor. | Yeni cihazın şarjı bütün gün gidiyor. | Kütüphane pazartesi günleri kapalıdır. | 0.886 | 0.298 | +0.588 | ✓ ANLAMLI |
| 4 | Doktor randevusu almak istiyorum. | Hekime muayene için sıra almak istiyorum. | Evimin anahtarını kaybettim. | 0.823 | 0.347 | +0.476 | ✓ ANLAMLI |
| 5 | Bu film beni çok etkiledi. | Bu sinema filmi üzerimde derin bir iz bıraktı. | Şehirler arası otobüs bileti aldım. | 0.910 | 0.438 | +0.472 | ✓ ANLAMLI |

![O2](isi_haritasi_O2.png)

### Z1 · Zor · Ağır ek alan kelimeler (eklemeli yapı)

- **Ne ölçüyor:** Türkçede bir köke çok sayıda ek gelebilir (ev → evlerimizden). Model, ekli halleri hâlâ köke ve birbirine yakın görüyor mu?
- **Geçme koşulu:** Bir kelimenin kendi ailesindeki kelimelere ortalama benzerliği, diğer ailelere ortalama benzerliğinden yüksekse geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 15/15 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans yaklaşık %50

| Kelime | Aile | Aile içi ortalama | Diğer ailelerle ortalama | Fark | Sonuç |
|---|---|---|---|---|---|
| ev | aile: ev | 0.871 | 0.581 | +0.290 | ✓ ANLAMLI |
| evlerimizden | aile: ev | 0.848 | 0.567 | +0.281 | ✓ ANLAMLI |
| evdekiler | aile: ev | 0.857 | 0.537 | +0.320 | ✓ ANLAMLI |
| kitap | aile: kitap | 0.869 | 0.565 | +0.304 | ✓ ANLAMLI |
| kitaplarımızdan | aile: kitap | 0.861 | 0.551 | +0.311 | ✓ ANLAMLI |
| kitapçıdan | aile: kitap | 0.840 | 0.509 | +0.331 | ✓ ANLAMLI |
| okul | aile: okul | 0.917 | 0.538 | +0.380 | ✓ ANLAMLI |
| okullarımızdaki | aile: okul | 0.870 | 0.510 | +0.360 | ✓ ANLAMLI |
| okuldan | aile: okul | 0.888 | 0.539 | +0.348 | ✓ ANLAMLI |
| deniz | aile: deniz | 0.875 | 0.543 | +0.331 | ✓ ANLAMLI |
| denizcilerimizin | aile: deniz | 0.778 | 0.487 | +0.290 | ✓ ANLAMLI |
| denizden | aile: deniz | 0.858 | 0.534 | +0.323 | ✓ ANLAMLI |
| araba | aile: araba | 0.913 | 0.529 | +0.384 | ✓ ANLAMLI |
| arabalarımızla | aile: araba | 0.871 | 0.515 | +0.355 | ✓ ANLAMLI |
| arabadaki | aile: araba | 0.904 | 0.537 | +0.367 | ✓ ANLAMLI |

![Z1](isi_haritasi_Z1.png)

### Z2 · Zor · Türkçe karakter kullanmadan yazım

- **Ne ölçüyor:** İnsanlar sık sık ç, ğ, ı, ö, ş, ü yerine c, g, i, o, s, u yazar. Çapa cümle düzgün Türkçe, diğer ikisi aksansız. Model yine de anlamı eşleştirebiliyor mu?
- **Geçme koşulu:** Aksansız yazılmış aynı cümle (+), aksansız yazılmış farklı cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 5/5 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Çocuğun öğretmeni bugün okula gelmedi. | Cocugun ogretmeni bugun okula gelmedi. | Cocugun annesi bugun markete gitti. | 0.825 | 0.287 | +0.538 | ✓ ANLAMLI |
| 2 | Şirketin yönetim kurulu yeni bütçeyi onayladı. | Sirketin yonetim kurulu yeni butceyi onayladi. | Sirketin yemekhanesi yeni menuyu duyurdu. | 0.869 | 0.560 | +0.309 | ✓ ANLAMLI |
| 3 | Dün akşam İstanbul'da şiddetli yağış etkili oldu. | Dun aksam Istanbul'da siddetli yagis etkili oldu. | Dun aksam Istanbul'da buyuk bir konser verildi. | 0.881 | 0.657 | +0.224 | ✓ ANLAMLI |
| 4 | Öğrenciler sınav sonuçlarını merakla bekliyor. | Ogrenciler sinav sonuclarini merakla bekliyor. | Ogrenciler okul gezisini merakla bekliyor. | 0.945 | 0.711 | +0.234 | ✓ ANLAMLI |
| 5 | Güzel bir gün geçirdik, çok eğlendik. | Guzel bir gun gecirdik, cok eglendik. | Guzel bir gun degildi, cok yorulduk. | 0.920 | 0.752 | +0.168 | ✓ ANLAMLI |

![Z2](isi_haritasi_Z2.png)

### Z3 · Zor · Deyimler

- **Ne ölçüyor:** Deyimin gerçek anlamı kelimelerinden çıkmaz (ağzı kulaklarına varmak = çok mutlu olmak). Model deyimin anlamını yakalıyor mu, yoksa kelimelere mi takılıyor?
- **Geçme koşulu:** Deyimin anlamını anlatan cümle (+), zıt anlamlı ya da kelimesi kelimesine yorumlanan cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 2/5 anlamlı, 0 sınırda, 3 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Patronun açıklamasını duyunca yüreğine su serpildi. | Patronun açıklamasını duyunca rahatladı. | Patronun açıklamasını duyunca çok endişelendi. | 0.778 | 0.910 | -0.132 | ✗ KALDI |
| 2 | Yeni işe başlayınca ağzı kulaklarına vardı. | Yeni işe başlayınca çok mutlu oldu. | Yeni işe başlayınca kulağına bir ağrı girdi. | 0.788 | 0.796 | -0.008 | ✗ KALDI |
| 3 | Terfi haberini alınca ayakları yerden kesildi. | Terfi haberini alınca çok sevindi. | Terfi haberini alınca çok üzüldü. | 0.665 | 0.781 | -0.115 | ✗ KALDI |
| 4 | Çocuk bu oyuna kafayı taktı. | Çocuk bu oyuna aşırı derecede takıntılı hale geldi. | Çocuk bu oyundan hiç hoşlanmadı. | 0.951 | 0.741 | +0.210 | ✓ ANLAMLI |
| 5 | Müdür sorumluluk alıp elini taşın altına koydu. | Müdür riski göze alarak sorumluluk üstlendi. | Müdür sorumluluktan kaçıp elini taşın altından çekti. | 0.872 | 0.737 | +0.135 | ✓ ANLAMLI |

![Z3](isi_haritasi_Z3.png)

### C1 · Çok Zor · Olumsuzlama (değil / yok / -ma)

- **Ne ölçüyor:** Tuzak cümle, çapa cümlenin tersini söylüyor ama neredeyse aynı kelimelerle yazılmış. Embedding modelleri bu konuda klasik olarak zayıftır.
- **Geçme koşulu:** Aynı anlama gelen cümle (+), zıt anlamlı cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 5/5 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Bu köprüden kamyonlar geçebilir. | Kamyonların bu köprüyü kullanmasına izin var. | Bu köprüden kamyonlar geçemez. | 0.929 | 0.748 | +0.181 | ✓ ANLAMLI |
| 2 | Toplantıya herkes katıldı. | Toplantıda eksik kimse yoktu. | Toplantıya hiç kimse katılmadı. | 0.827 | 0.677 | +0.150 | ✓ ANLAMLI |
| 3 | Mağaza pazar günleri açıktır. | Dükkân pazar günü hizmet veriyor. | Mağaza pazar günleri kapalıdır. | 0.870 | 0.741 | +0.130 | ✓ ANLAMLI |
| 4 | Sınavı geçmek için yeterli puan aldı. | Sınavdan geçecek kadar puan topladı. | Sınavı geçmek için yeterli puan alamadı. | 0.946 | 0.734 | +0.212 | ✓ ANLAMLI |
| 5 | Bu yazılım Windows'ta çalışır. | Bu program Windows üzerinde sorunsuz çalışıyor. | Bu yazılım Windows'ta çalışmaz. | 0.945 | 0.748 | +0.196 | ✓ ANLAMLI |

![C1](isi_haritasi_C1.png)

### C2 · Çok Zor · Kim kime yaptı? (özne-nesne değişimi)

- **Ne ölçüyor:** Türkçede kelime sırası serbesttir, rolü ekler belirler. 'Ali Ayşe'ye verdi' ile 'Ayşe'ye Ali verdi' aynı anlamdır. 'Ayşe Ali'ye verdi' ise farklıdır. Model sıraya mı bakıyor, eklere mi?
- **Geçme koşulu:** Sırası değişmiş ama anlamı aynı cümle (+), roller yer değiştirmiş cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 0/5 anlamlı, 4 sınırda, 1 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Ali Ayşe'ye kitabı verdi. | Kitabı Ayşe'ye Ali verdi. | Ayşe Ali'ye kitabı verdi. | 0.944 | 0.951 | -0.008 | ✗ KALDI |
| 2 | Müdür çalışanı tebrik etti. | Çalışanı müdür tebrik etti. | Çalışan müdürü tebrik etti. | 0.981 | 0.962 | +0.019 | ~ SINIRDA |
| 3 | Kedi köpeği kovaladı. | Köpeği kedi kovaladı. | Köpek kediyi kovaladı. | 0.870 | 0.868 | +0.002 | ~ SINIRDA |
| 4 | Öğretmen öğrenciye ödev verdi. | Öğrenciye ödevi öğretmen verdi. | Öğrenci öğretmene ödev verdi. | 0.924 | 0.916 | +0.008 | ~ SINIRDA |
| 5 | Mehmet Zeynep'i aradı. | Zeynep'i Mehmet aradı. | Zeynep Mehmet'i aradı. | 0.946 | 0.932 | +0.013 | ~ SINIRDA |

![C2](isi_haritasi_C2.png)

### C3 · Çok Zor · Çok anlamlı kelimeler (çay, yüz, demir, dil, yaz)

- **Ne ölçüyor:** Tuzak cümle çapayla aynı kelimeyi taşıyor ama başka anlamda kullanıyor. Doğru cümle ise aynı kelimeyi hiç içermiyor. Model kelimeye mi, anlama mı bakıyor?
- **Geçme koşulu:** Aynı anlamdaki cümle (+), aynı kelimeyi taşıyan ama başka anlamdaki cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 4/5 anlamlı, 0 sınırda, 1 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Dün akşam çay demledik. | Akşam yemeğinden sonra sıcak bir içecek hazırladık. | Dün akşam çay kenarında yürüdük. | 0.690 | 0.848 | -0.158 | ✗ KALDI |
| 2 | Aynaya bakınca yüzümün çok solgun olduğunu gördüm. | Aynada çehrem çok soluk görünüyordu. | Kutuda yüz adet boncuk vardı. | 0.934 | 0.434 | +0.500 | ✓ ANLAMLI |
| 3 | Gemi limana yanaştı ve demir attı. | Tekne iskeleye yanaşıp çapa bıraktı. | Demir ve çelik üretimi bu yıl arttı. | 0.719 | 0.349 | +0.371 | ✓ ANLAMLI |
| 4 | Dilimi yaktığım için çorba içemedim. | Ağzım yandığı için çorbayı yiyemedim. | Dil öğrenmek için her gün pratik yapıyorum. | 0.902 | 0.408 | +0.494 | ✓ ANLAMLI |
| 5 | Bu yaz tatile gideceğiz. | Bu sezonun sıcak aylarında seyahate çıkacağız. | Bana bu adresi kâğıda yaz. | 0.779 | 0.390 | +0.388 | ✓ ANLAMLI |

![C3](isi_haritasi_C3.png)

### C4 · Çok Zor · Sayılar (4 mü 40 mı?)

- **Ne ölçüyor:** Çapada sayı rakamla yazılı, doğru cümlede aynı sayı yazıyla. Tuzakta rakam neredeyse aynı ama değer çok farklı (5 ile 35, 2 ile 20 gibi).
- **Geçme koşulu:** Aynı değeri yazıyla söyleyen cümle (+), rakamı benzeyen ama değeri farklı cümleden (−) daha yakın çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 3/5 anlamlı, 0 sınırda, 2 kaldı. Rastgele tahminle şans %50

| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |
|---|---|---|---|---|---|---|---|
| 1 | Faiz oranı yüzde 4 oldu. | Faizler yüzde dörde ayarlandı. | Faiz oranı yüzde 40 oldu. | 0.943 | 0.870 | +0.073 | ✓ ANLAMLI |
| 2 | Sıcaklık bugün 5 derece olacak. | Bugün hava beş derece civarında. | Sıcaklık bugün 35 derece olacak. | 0.945 | 0.759 | +0.186 | ✓ ANLAMLI |
| 3 | Kargo 2 gün içinde teslim edilir. | Gönderi iki günde elinize ulaşır. | Kargo 20 gün içinde teslim edilir. | 0.840 | 0.853 | -0.013 | ✗ KALDI |
| 4 | Bilet fiyatı 100 liradan başlıyor. | Biletler yüz liradan itibaren satılıyor. | Bilet fiyatı 1000 liradan başlıyor. | 0.841 | 0.854 | -0.013 | ✗ KALDI |
| 5 | Sınıfta 12 öğrenci var. | Derslikte on iki öğrenci bulunuyor. | Sınıfta 120 öğrenci var. | 0.934 | 0.867 | +0.068 | ✓ ANLAMLI |

![C4](isi_haritasi_C4.png)

### C5 · Çok Zor · Türkçe soru → İngilizce belge

- **Ne ölçüyor:** Soru Türkçe, belgeler İngilizce. Model Türkçe odaklı eğitildi. Diller arası eşleştirmeyi ne kadar yapabiliyor?
- **Geçme koşulu:** Doğru İngilizce belge 1. sırada çıkarsa geçer. Fark 0.05'in altındaysa sınırda sayılır.
- **Sonuç:** 6/6 anlamlı, 0 sınırda, 0 kaldı. Rastgele tahminle şans yaklaşık %17 (6 belge)

| # | Soru | Doğru belge | Doğru belge skoru | En yüksek yanlış skor | Fark | Sıra | Sonuç | Modelin seçtiği belge |
|---|---|---|---|---|---|---|---|---|
| 1 | Şifremi unuttum, nasıl yenileyebilirim? | To reset your password, click the 'Forgot password' link on… | 0.628 | 0.141 | +0.488 | 1 | ✓ ANLAMLI |  |
| 2 | Müze hangi saatlerde ziyaret edilebilir? | The museum is open from nine to five, Tuesday through Sunda… | 0.672 | 0.225 | +0.446 | 1 | ✓ ANLAMLI |  |
| 3 | Makarna ne kadar pişirilmeli? | Boil the pasta for ten minutes and then drain it. | 0.560 | 0.142 | +0.419 | 1 | ✓ ANLAMLI |  |
| 4 | Şirketin gelirleri bu çeyrekte nasıl değişti? | The company reported a ten percent increase in quarterly re… | 0.588 | 0.046 | +0.542 | 1 | ✓ ANLAMLI |  |
| 5 | Spor yapmanın kalp sağlığına faydası var mı? | Regular exercise reduces the risk of heart disease. | 0.638 | 0.111 | +0.527 | 1 | ✓ ANLAMLI |  |
| 6 | Havalimanına giden tren ne sıklıkla kalkıyor? | The train to the airport leaves every thirty minutes from p… | 0.562 | 0.242 | +0.320 | 1 | ✓ ANLAMLI |  |

![C5](isi_haritasi_C5.png)
