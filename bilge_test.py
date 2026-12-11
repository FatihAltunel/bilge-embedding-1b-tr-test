# -*- coding: utf-8 -*-
"""
Bilge-embedding-1B test paketi: Orta / Zor / Çok Zor

10 test, 66 örnek. Her örnekte modelin doğru seçeneği yanlış olandan daha
yakın bulup bulmadığına bakılır. Ayrıntılar: README.md

Çalıştırma (sanal ortam aktifken):
    python bilge_test.py                                    # modeli Hugging Face'ten indirir
    python bilge_test.py --model C:\\bilge-test\\model --offline   # önceden indirilmiş klasörden

Çıktılar (varsayılan results/ klasörü):
    rapor.md                   -> okunabilir rapor (tüm testler, tüm örnekler)
    sonuclar.csv               -> ham sonuçlar (Excel'de açılır, ; ayraçlı)
    ozet_seviyeler.png         -> tüm testlerin özet grafiği
    isi_haritasi_<test>.png    -> her test için ısı haritası

Seçenekler:
    --model  <ad|klasör>  Hugging Face model adı ya da yerel klasör
                          (varsayılan BILGEM-AI/Bilge-embedding-1B)
    --offline             internete çıkma, yalnızca yerel dosyaları / önbelleği kullan
    --out    <klasör>     çıktı klasörü (varsayılan results)
    --esik   <sayı>       anlamlı geçiş için gereken en küçük fark (varsayılan 0.05)
    --no-prompt           benzerlik testlerinde modelin "sts" yönergesini kullanma

Sonuç türleri:
    ANLAMLI  -> doğru seçenek kazandı ve fark eşiğin üstünde
    SINIRDA  -> doğru seçenek kazandı ama fark eşiğin altında (gürültü olabilir)
    KALDI    -> yanlış seçenek kazandı (ya da eşitlik)
"""
import os
import sys
import time
import csv
import argparse
import datetime

os.environ["TRANSFORMERS_VERBOSITY"] = "error"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = "DejaVu Sans"   # Türkçe karakterleri ve ✓ ✗ işaretlerini destekler

LEVELS = ["Orta", "Zor", "Çok Zor"]
LEVEL_COLORS = {"Orta": "#2a9d8f", "Zor": "#e9a820", "Çok Zor": "#e76f51"}

DEFAULT_MODEL = "BILGEM-AI/Bilge-embedding-1B"
DEFAULT_THRESHOLD = 0.05
STATUS_MARK = {"anlamli": "✓", "sinirda": "~", "kaldi": "✗"}
STATUS_TEXT = {"anlamli": "ANLAMLI", "sinirda": "SINIRDA", "kaldi": "KALDI"}


def status_of(margin, threshold):
    if margin <= 0:
        return "kaldi"
    return "anlamli" if margin >= threshold else "sinirda"

# ---------------------------------------------------------------------------
# TEST VERİSİ
# ---------------------------------------------------------------------------
# kind:
#   retrieval -> sorulara doğru belgeyi bulma (encode_query / encode_document)
#   triplet   -> (çapa, anlamdaş, tuzak): anlamdaş, tuzaktan daha yakın mı?
#   groups    -> kelime aileleri: aynı aileden olanlar birbirine daha yakın mı?

TESTS = [
    # ------------------------------------------------------------------ ORTA
    {
        "id": "O1", "level": "Orta", "kind": "retrieval",
        "name": "Soru → doğru belgeyi bulma",
        "ne": "Soruyla belge arasında kelime örtüşmesi az. 10 belge arasından doğru olanı bulabiliyor mu?",
        "kriter": "Doğru belge 1. sırada çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %10",
        "queries": [
            "Bilgisayarım aşırı ısınıyor, ne yapabilirim?",
            "Ev sahibine parayı hangi tarihte yatırmam gerekiyor?",
            "Üzüm bitkisinin yapraklarıyla hangi yemek yapılır?",
            "Rezervasyonumun tarihini değiştirebilir miyim?",
            "Moralimi yükseltmek için günlük alışkanlıklarım ne olmalı?",
            "Faiz kararı ve fiyat artışları hakkında son açıklama ne?",
            "Evcil hayvanımın kıllarının her yere dağılmasını nasıl önlerim?",
            "Osmanlı hangi yıl Konstantinopolis'e girdi?",
            "Kod yazarken tekrarlayan işlemleri kısaltmanın yolu var mı?",
            "Evimin çatısına kurduğum paneller elektriği nasıl üretir?",
        ],
        "docs": [
            "Dizüstü bilgisayarlarda fan temizliği ve termal macun yenilemek sıcaklığı düşürür.",
            "Kira bedeli, sözleşmede aksi belirtilmedikçe her ayın başında ödenir.",
            "Zeytinyağlı yaprak sarma yapmak için asma yaprakları haşlanır, pirinçli harçla doldurulup sarılır.",
            "Uçak biletinde değişiklik yapmak istiyorsanız havayolu şirketinin müşteri hizmetleriyle iletişime geçmelisiniz.",
            "Düzenli spor yapmak ve yeterli uyumak ruh halini olumlu etkiler.",
            "Merkez Bankası politika faizini sabit tutarak enflasyonla mücadele kararlılığını vurguladı.",
            "Kedinizin tüy dökümünü azaltmak için düzenli tarama ve dengeli beslenme önerilir.",
            "Fatih Sultan Mehmet 1453'te İstanbul'u fethederek Bizans İmparatorluğu'na son verdi.",
            "Python'da liste üreteçleri, döngüleri tek satırda yazmanızı sağlar.",
            "Güneş enerjisi panelleri, ışığı doğrudan elektriğe çeviren fotovoltaik hücrelerden oluşur.",
        ],
        "gold": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    },
    {
        "id": "O2", "level": "Orta", "kind": "triplet",
        "name": "Aynı anlama gelen cümleyi tanıma",
        "ne": "Farklı kelimelerle söylenmiş aynı anlamdaki cümle, alakasız bir cümleden daha yakın çıkıyor mu?",
        "kriter": "Anlamdaş cümle (+), tuzak cümleden (−) daha yüksek benzerlik alırsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Toplantı yarına ertelendi.", "Görüşme bir gün sonraya alındı.", "Yemekhane bugün kapalı."),
            ("Çocuklar parkta top oynuyor.", "Küçükler bahçede futbol oynuyor.", "Bu ay elektrik faturası çok yüksek geldi."),
            ("Yeni telefonun bataryası gün boyu dayanıyor.", "Yeni cihazın şarjı bütün gün gidiyor.", "Kütüphane pazartesi günleri kapalıdır."),
            ("Doktor randevusu almak istiyorum.", "Hekime muayene için sıra almak istiyorum.", "Evimin anahtarını kaybettim."),
            ("Bu film beni çok etkiledi.", "Bu sinema filmi üzerimde derin bir iz bıraktı.", "Şehirler arası otobüs bileti aldım."),
        ],
    },
    # ------------------------------------------------------------------- ZOR
    {
        "id": "Z1", "level": "Zor", "kind": "groups",
        "name": "Ağır ek alan kelimeler (eklemeli yapı)",
        "ne": "Türkçede bir köke çok sayıda ek gelebilir (ev → evlerimizden). Model, ekli halleri hâlâ köke ve birbirine yakın görüyor mu?",
        "kriter": "Bir kelimenin kendi ailesindeki kelimelere ortalama benzerliği, diğer ailelere ortalama benzerliğinden yüksekse geçer.",
        "sans": "Rastgele tahminle şans yaklaşık %50",
        "groups": {
            "ev": ["ev", "evlerimizden", "evdekiler"],
            "kitap": ["kitap", "kitaplarımızdan", "kitapçıdan"],
            "okul": ["okul", "okullarımızdaki", "okuldan"],
            "deniz": ["deniz", "denizcilerimizin", "denizden"],
            "araba": ["araba", "arabalarımızla", "arabadaki"],
        },
    },
    {
        "id": "Z2", "level": "Zor", "kind": "triplet",
        "name": "Türkçe karakter kullanmadan yazım",
        "ne": "İnsanlar sık sık ç, ğ, ı, ö, ş, ü yerine c, g, i, o, s, u yazar. Çapa cümle düzgün Türkçe, diğer ikisi aksansız. Model yine de anlamı eşleştirebiliyor mu?",
        "kriter": "Aksansız yazılmış aynı cümle (+), aksansız yazılmış farklı cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Çocuğun öğretmeni bugün okula gelmedi.", "Cocugun ogretmeni bugun okula gelmedi.", "Cocugun annesi bugun markete gitti."),
            ("Şirketin yönetim kurulu yeni bütçeyi onayladı.", "Sirketin yonetim kurulu yeni butceyi onayladi.", "Sirketin yemekhanesi yeni menuyu duyurdu."),
            ("Dün akşam İstanbul'da şiddetli yağış etkili oldu.", "Dun aksam Istanbul'da siddetli yagis etkili oldu.", "Dun aksam Istanbul'da buyuk bir konser verildi."),
            ("Öğrenciler sınav sonuçlarını merakla bekliyor.", "Ogrenciler sinav sonuclarini merakla bekliyor.", "Ogrenciler okul gezisini merakla bekliyor."),
            ("Güzel bir gün geçirdik, çok eğlendik.", "Guzel bir gun gecirdik, cok eglendik.", "Guzel bir gun degildi, cok yorulduk."),
        ],
    },
    {
        "id": "Z3", "level": "Zor", "kind": "triplet",
        "name": "Deyimler",
        "ne": "Deyimin gerçek anlamı kelimelerinden çıkmaz (ağzı kulaklarına varmak = çok mutlu olmak). Model deyimin anlamını yakalıyor mu, yoksa kelimelere mi takılıyor?",
        "kriter": "Deyimin anlamını anlatan cümle (+), zıt anlamlı ya da kelimesi kelimesine yorumlanan cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Patronun açıklamasını duyunca yüreğine su serpildi.", "Patronun açıklamasını duyunca rahatladı.", "Patronun açıklamasını duyunca çok endişelendi."),
            ("Yeni işe başlayınca ağzı kulaklarına vardı.", "Yeni işe başlayınca çok mutlu oldu.", "Yeni işe başlayınca kulağına bir ağrı girdi."),
            ("Terfi haberini alınca ayakları yerden kesildi.", "Terfi haberini alınca çok sevindi.", "Terfi haberini alınca çok üzüldü."),
            ("Çocuk bu oyuna kafayı taktı.", "Çocuk bu oyuna aşırı derecede takıntılı hale geldi.", "Çocuk bu oyundan hiç hoşlanmadı."),
            ("Müdür sorumluluk alıp elini taşın altına koydu.", "Müdür riski göze alarak sorumluluk üstlendi.", "Müdür sorumluluktan kaçıp elini taşın altından çekti."),
        ],
    },
    # --------------------------------------------------------------- ÇOK ZOR
    {
        "id": "C1", "level": "Çok Zor", "kind": "triplet",
        "name": "Olumsuzlama (değil / yok / -ma)",
        "ne": "Tuzak cümle, çapa cümlenin tersini söylüyor ama neredeyse aynı kelimelerle yazılmış. Embedding modelleri bu konuda klasik olarak zayıftır.",
        "kriter": "Aynı anlama gelen cümle (+), zıt anlamlı cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Bu köprüden kamyonlar geçebilir.", "Kamyonların bu köprüyü kullanmasına izin var.", "Bu köprüden kamyonlar geçemez."),
            ("Toplantıya herkes katıldı.", "Toplantıda eksik kimse yoktu.", "Toplantıya hiç kimse katılmadı."),
            ("Mağaza pazar günleri açıktır.", "Dükkân pazar günü hizmet veriyor.", "Mağaza pazar günleri kapalıdır."),
            ("Sınavı geçmek için yeterli puan aldı.", "Sınavdan geçecek kadar puan topladı.", "Sınavı geçmek için yeterli puan alamadı."),
            ("Bu yazılım Windows'ta çalışır.", "Bu program Windows üzerinde sorunsuz çalışıyor.", "Bu yazılım Windows'ta çalışmaz."),
        ],
    },
    {
        "id": "C2", "level": "Çok Zor", "kind": "triplet",
        "name": "Kim kime yaptı? (özne-nesne değişimi)",
        "ne": "Türkçede kelime sırası serbesttir, rolü ekler belirler. 'Ali Ayşe'ye verdi' ile 'Ayşe'ye Ali verdi' aynı anlamdır. 'Ayşe Ali'ye verdi' ise farklıdır. Model sıraya mı bakıyor, eklere mi?",
        "kriter": "Sırası değişmiş ama anlamı aynı cümle (+), roller yer değiştirmiş cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Ali Ayşe'ye kitabı verdi.", "Kitabı Ayşe'ye Ali verdi.", "Ayşe Ali'ye kitabı verdi."),
            ("Müdür çalışanı tebrik etti.", "Çalışanı müdür tebrik etti.", "Çalışan müdürü tebrik etti."),
            ("Kedi köpeği kovaladı.", "Köpeği kedi kovaladı.", "Köpek kediyi kovaladı."),
            ("Öğretmen öğrenciye ödev verdi.", "Öğrenciye ödevi öğretmen verdi.", "Öğrenci öğretmene ödev verdi."),
            ("Mehmet Zeynep'i aradı.", "Zeynep'i Mehmet aradı.", "Zeynep Mehmet'i aradı."),
        ],
    },
    {
        "id": "C3", "level": "Çok Zor", "kind": "triplet",
        "name": "Çok anlamlı kelimeler (çay, yüz, demir, dil, yaz)",
        "ne": "Tuzak cümle çapayla aynı kelimeyi taşıyor ama başka anlamda kullanıyor. Doğru cümle ise aynı kelimeyi hiç içermiyor. Model kelimeye mi, anlama mı bakıyor?",
        "kriter": "Aynı anlamdaki cümle (+), aynı kelimeyi taşıyan ama başka anlamdaki cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Dün akşam çay demledik.", "Akşam yemeğinden sonra sıcak bir içecek hazırladık.", "Dün akşam çay kenarında yürüdük."),
            ("Aynaya bakınca yüzümün çok solgun olduğunu gördüm.", "Aynada çehrem çok soluk görünüyordu.", "Kutuda yüz adet boncuk vardı."),
            ("Gemi limana yanaştı ve demir attı.", "Tekne iskeleye yanaşıp çapa bıraktı.", "Demir ve çelik üretimi bu yıl arttı."),
            ("Dilimi yaktığım için çorba içemedim.", "Ağzım yandığı için çorbayı yiyemedim.", "Dil öğrenmek için her gün pratik yapıyorum."),
            ("Bu yaz tatile gideceğiz.", "Bu sezonun sıcak aylarında seyahate çıkacağız.", "Bana bu adresi kâğıda yaz."),
        ],
    },
    {
        "id": "C4", "level": "Çok Zor", "kind": "triplet",
        "name": "Sayılar (4 mü 40 mı?)",
        "ne": "Çapada sayı rakamla yazılı, doğru cümlede aynı sayı yazıyla. Tuzakta rakam neredeyse aynı ama değer çok farklı (5 ile 35, 2 ile 20 gibi).",
        "kriter": "Aynı değeri yazıyla söyleyen cümle (+), rakamı benzeyen ama değeri farklı cümleden (−) daha yakın çıkarsa geçer.",
        "sans": "Rastgele tahminle şans %50",
        "items": [
            ("Faiz oranı yüzde 4 oldu.", "Faizler yüzde dörde ayarlandı.", "Faiz oranı yüzde 40 oldu."),
            ("Sıcaklık bugün 5 derece olacak.", "Bugün hava beş derece civarında.", "Sıcaklık bugün 35 derece olacak."),
            ("Kargo 2 gün içinde teslim edilir.", "Gönderi iki günde elinize ulaşır.", "Kargo 20 gün içinde teslim edilir."),
            ("Bilet fiyatı 100 liradan başlıyor.", "Biletler yüz liradan itibaren satılıyor.", "Bilet fiyatı 1000 liradan başlıyor."),
            ("Sınıfta 12 öğrenci var.", "Derslikte on iki öğrenci bulunuyor.", "Sınıfta 120 öğrenci var."),
        ],
    },
    {
        "id": "C5", "level": "Çok Zor", "kind": "retrieval",
        "name": "Türkçe soru → İngilizce belge",
        "ne": "Soru Türkçe, belgeler İngilizce. Model Türkçe odaklı eğitildi. Diller arası eşleştirmeyi ne kadar yapabiliyor?",
        "kriter": "Doğru İngilizce belge 1. sırada çıkarsa geçer.",
        "sans": "Rastgele tahminle şans yaklaşık %17 (6 belge)",
        "queries": [
            "Şifremi unuttum, nasıl yenileyebilirim?",
            "Müze hangi saatlerde ziyaret edilebilir?",
            "Makarna ne kadar pişirilmeli?",
            "Şirketin gelirleri bu çeyrekte nasıl değişti?",
            "Spor yapmanın kalp sağlığına faydası var mı?",
            "Havalimanına giden tren ne sıklıkla kalkıyor?",
        ],
        "docs": [
            "To reset your password, click the 'Forgot password' link on the login page.",
            "The museum is open from nine to five, Tuesday through Sunday.",
            "Boil the pasta for ten minutes and then drain it.",
            "The company reported a ten percent increase in quarterly revenue.",
            "Regular exercise reduces the risk of heart disease.",
            "The train to the airport leaves every thirty minutes from platform two.",
        ],
        "gold": [0, 1, 2, 3, 4, 5],
    },
]


# ---------------------------------------------------------------------------
# YARDIMCI FONKSİYONLAR
# ---------------------------------------------------------------------------
def short(s, n):
    s = str(s).replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def unit(x):
    """Her satırı uzunluğu 1 olacak şekilde normalize eder."""
    x = np.asarray(x, dtype=np.float32)
    return x / np.linalg.norm(x, axis=1, keepdims=True)


class Encoder:
    """sentence-transformers modelini üç farklı kullanım şekliyle sarar."""

    def __init__(self, model, use_sts_prompt=True):
        self.model = model
        self.use_sts_prompt = use_sts_prompt
        self.kw = dict(batch_size=16, show_progress_bar=False, convert_to_numpy=True)

    def sym(self, texts):
        """Simetrik benzerlik (iki cümleyi karşılaştırma). Modelin 'sts' yönergesini kullanır."""
        if self.use_sts_prompt:
            try:
                return self.model.encode(list(texts), prompt_name="sts", **self.kw)
            except (ValueError, KeyError) as e:
                print(f"  [uyarı] 'sts' yönergesi bulunamadı ({e}); yönergesiz devam ediliyor.")
                self.use_sts_prompt = False
        return self.model.encode(list(texts), **self.kw)

    def query(self, texts):
        return self.model.encode_query(list(texts), **self.kw)

    def doc(self, texts):
        return self.model.encode_document(list(texts), **self.kw)


# ---------------------------------------------------------------------------
# TEST ÇALIŞTIRICILAR
# ---------------------------------------------------------------------------
def make_item(no, a, b, c, pos, neg, rank, thr):
    margin = float(pos - neg)
    st = status_of(margin, thr)
    return dict(no=no, text_a=a, text_b=b, text_c=c, sim_pos=float(pos), sim_neg=float(neg),
                margin=margin, rank=rank, status=st, passed=(st != "kaldi"))


def run_retrieval(enc, t, thr):
    Q = unit(enc.query(t["queries"]))
    D = unit(enc.doc(t["docs"]))
    S = Q @ D.T
    items = []
    for i, row in enumerate(S):
        g = t["gold"][i]
        gold_s = float(row[g])
        best_wrong = float(np.delete(row, g).max())
        top = int(row.argmax())
        rank = 1 + int((row > gold_s).sum())
        items.append(make_item(i + 1, t["queries"][i], t["docs"][g], t["docs"][top],
                               gold_s, best_wrong, rank, thr))
    return dict(
        matrix=S, items=items,
        row_labels=[f"{STATUS_MARK[it['status']]} S{i+1}: {short(q, 38)}"
                    for i, (it, q) in enumerate(zip(items, t["queries"]))],
        col_labels=[f"B{j+1}: {short(d, 26)}" for j, d in enumerate(t["docs"])],
        gold=list(t["gold"]),
    )


def run_triplet(enc, t, thr):
    A = [x[0] for x in t["items"]]
    P = [x[1] for x in t["items"]]
    N = [x[2] for x in t["items"]]
    EA, EP, EN = unit(enc.sym(A)), unit(enc.sym(P)), unit(enc.sym(N))
    sp = (EA * EP).sum(1)
    sn = (EA * EN).sum(1)
    items = [make_item(i + 1, A[i], P[i], N[i], sp[i], sn[i], "", thr) for i in range(len(A))]
    return dict(
        matrix=np.stack([sp, sn], axis=1), items=items,
        row_labels=[f"{STATUS_MARK[it['status']]} {short(a, 46)}" for it, a in zip(items, A)],
        col_labels=["Anlamdaş cümle (+)", "Tuzak cümle (−)"],
    )


def run_groups(enc, t, thr):
    words, gid, gname = [], [], []
    for gi, (g, ws) in enumerate(t["groups"].items()):
        words += ws
        gid += [gi] * len(ws)
        gname += [g] * len(ws)
    E = unit(enc.sym(words))
    S = E @ E.T
    gid = np.array(gid)
    items = []
    for i, w in enumerate(words):
        same = gid == gid[i]
        same[i] = False
        within = float(S[i][same].mean())
        between = float(S[i][gid != gid[i]].mean())
        items.append(make_item(i + 1, w, f"aile: {gname[i]}", "", within, between, "", thr))
    return dict(
        matrix=S, items=items,
        row_labels=[f"{STATUS_MARK[it['status']]} {w}" for it, w in zip(items, words)],
        col_labels=list(words),
        group_ids=gid.tolist(),
    )


RUNNERS = {"retrieval": run_retrieval, "triplet": run_triplet, "groups": run_groups}


# ---------------------------------------------------------------------------
# GRAFİKLER
# ---------------------------------------------------------------------------
def counts_of(items):
    c = {"anlamli": 0, "sinirda": 0, "kaldi": 0}
    for it in items:
        c[it["status"]] += 1
    return c


def draw_heatmap(t, res, cnt, total, thr, path):
    S = res["matrix"]
    nrow, ncol = S.shape
    big = ncol > 8
    triplet = t["kind"] == "triplet"
    fig_w = 9.5 if triplet else max(7.5, 0.62 * ncol + 6.5)
    fig_h = max(3.6, 0.5 * nrow + 2.8)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    im = ax.imshow(S, cmap="YlGnBu", vmin=0.0, vmax=1.0, aspect="auto")

    ax.set_xticks(range(ncol))
    ax.set_yticks(range(nrow))
    ax.set_xticklabels(res["col_labels"], rotation=0 if triplet else 40,
                       ha="center" if triplet else "right", fontsize=8)
    ax.set_yticklabels(res["row_labels"], fontsize=8)
    if triplet:
        ax.xaxis.tick_top()
        ax.xaxis.set_label_position("top")

    fs = 7 if big else 9
    for i in range(nrow):
        for j in range(ncol):
            v = S[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=fs,
                    color="white" if v > 0.55 else "#222222")

    if t["kind"] == "retrieval":
        for i, g in enumerate(res["gold"]):
            ax.add_patch(Rectangle((g - 0.5, i - 0.5), 1, 1, fill=False, edgecolor="#d00000", lw=2.6))
    if t["kind"] == "groups":
        gid = res["group_ids"]
        for k in range(1, len(gid)):
            if gid[k] != gid[k - 1]:
                ax.axhline(k - 0.5, color="white", lw=2.5)
                ax.axvline(k - 0.5, color="white", lw=2.5)

    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("kosinüs benzerliği (1 = çok yakın)", fontsize=8)

    sub = {
        "retrieval": "Kırmızı çerçeve = doğru belge. Çerçeveli kutu satırın en koyusuysa model doğru bulmuş.",
        "triplet": "Soldaki sütun sağdakinden daha koyuysa model doğru ayırmış.",
        "groups": "Beyaz çizgiler kelime ailelerini ayırır. Köşegen blokları (aile içi) koyu olmalı.",
    }[t["kind"]]
    legend_line = f"✓ anlamlı (fark ≥ {thr:.2f})   ~ sınırda (0 < fark < {thr:.2f})   ✗ kaldı"
    ax.set_title(
        f"{t['id']} · {t['level']} · {t['name']}\n"
        f"Anlamlı: {cnt['anlamli']}/{total}   Sınırda: {cnt['sinirda']}   Kaldı: {cnt['kaldi']}\n"
        f"{sub}\n{legend_line}",
        fontsize=9.5, loc="left", pad=34 if triplet else 14)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def draw_summary(summary_rows, level_scores, thr, title_suffix, path):
    n = len(summary_rows)
    fig, ax = plt.subplots(figsize=(10, 0.55 * n + 3.2))
    labels = [f"{r['id']} · {short(r['name'], 42)}" for r in summary_rows]
    strong = [100.0 * r["anlamli"] / r["total"] for r in summary_rows]
    weak = [100.0 * r["sinirda"] / r["total"] for r in summary_rows]
    colors = [LEVEL_COLORS[r["level"]] for r in summary_rows]
    y = np.arange(n)[::-1]

    ax.barh(y, strong, color=colors, height=0.62)
    ax.barh(y, weak, left=strong, color=colors, height=0.62, alpha=0.35, hatch="///", edgecolor="white")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlim(0, 125)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Örneklerin yüzdesi")
    for yi, r, s, w in zip(y, summary_rows, strong, weak):
        txt = f"{r['anlamli']}/{r['total']} anlamlı"
        if r["sinirda"]:
            txt += f" + {r['sinirda']} sınırda"
        ax.text(s + w + 1.5, yi, txt, va="center", fontsize=8.5)
    ax.axvline(50, color="#888888", ls="--", lw=1)
    ax.text(50.8, n - 0.45, "%50", color="#666666", fontsize=8)

    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    level_handles = [Rectangle((0, 0), 1, 1, color=LEVEL_COLORS[l]) for l in LEVELS]
    level_labels = [f"{l}: ort. %{level_scores[l]['anlamli']:.0f} anlamlı"
                    + (f" (+%{level_scores[l]['sinirda']:.0f} sınırda)" if level_scores[l]["sinirda"] else "")
                    for l in LEVELS]
    style_handles = [Rectangle((0, 0), 1, 1, facecolor="#777777"),
                     Rectangle((0, 0), 1, 1, facecolor="#777777", alpha=0.35, hatch="///", edgecolor="white")]
    style_labels = [f"Anlamlı geçiş (fark ≥ {thr:.2f})", "Sınırda geçiş (fark küçük)"]
    ax.legend(level_handles + style_handles, level_labels + style_labels,
              loc="upper center", bbox_to_anchor=(0.42, -0.10), ncol=2, fontsize=8.5, frameon=False)

    ax.set_title(f"Bilge-embedding-1B: test sonuçları özeti{title_suffix}", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# RAPOR
# ---------------------------------------------------------------------------
def md_escape(s):
    return str(s).replace("|", "\\|")


def pct(a, b):
    return 100.0 * a / b if b else 0.0


def write_report(path, meta, tests_out, summary_rows, level_scores):
    thr = meta["thr"]
    L = []
    L.append("# Bilge-embedding-1B Test Raporu\n")
    L.append(f"- Tarih: {meta['date']}")
    L.append(f"- Cihaz: {meta['device']}" + (f" (en yüksek GPU belleği: {meta['gpu_gb']:.2f} GB)" if meta["gpu_gb"] else ""))
    L.append(f"- Hassasiyet: {meta['dtype']}")
    L.append(f"- Model klasörü: `{meta['model']}`")
    L.append(f"- Benzerlik yönergesi (sts): {'açık' if meta['sts'] else 'kapalı'}")
    L.append(f"- Anlamlı fark eşiği: {thr:.2f}")
    L.append(f"- Toplam süre: {meta['elapsed']:.1f} sn (model yükleme dahil)\n")

    L.append("## Nasıl okunur?\n")
    L.append("- **Kosinüs benzerliği**: iki metnin vektörlerinin ne kadar aynı yönü gösterdiği. 1'e yakınsa anlamca çok yakın, 0'a yakınsa ilgisiz.")
    L.append("- Skorlar yüzde ya da olasılık değildir. **Sıralama ve fark** önemlidir (0,50 'yüzde 50 doğru' demek değildir).")
    L.append("- **Fark** = doğru seçeneğin skoru − en güçlü yanlış seçeneğin skoru. Pozitifse model doğru seçmiştir.")
    L.append(f"- **✓ ANLAMLI**: fark ≥ {thr:.2f}. Model doğru seçeneği açık bir farkla seçmiş.")
    L.append(f"- **~ SINIRDA**: 0 < fark < {thr:.2f}. Doğru seçenek kazanmış ama fark o kadar küçük ki gürültü olabilir; "
             "hassasiyet, donanım ya da küçük bir kelime değişikliğiyle sonuç tersine dönebilir.")
    L.append("- **✗ KALDI**: fark ≤ 0. Yanlış seçenek daha yakın bulunmuş.")
    L.append("- Farklı testlerin skorlarını birbiriyle kıyaslama: soru-belge eşleştirmede (O1, C5) skorlar doğal olarak "
             "daha düşük çıkar, cümle-cümle benzerlikte daha yüksek.")
    L.append("- Örnek sayıları küçüktür (5-15). Sonuçlar bir **fikir** verir, bilimsel bir kıyas değildir.\n")

    L.append("## Özet\n")
    L.append("| Seviye | Test | Anlamlı | Sınırda | Kaldı | Şans |")
    L.append("|---|---|---|---|---|---|")
    by_id = {t["id"]: t for t in TESTS}
    for r in summary_rows:
        t = by_id[r["id"]]
        L.append(f"| {r['level']} | **{r['id']}** {md_escape(r['name'])} | "
                 f"{r['anlamli']}/{r['total']} (%{pct(r['anlamli'], r['total']):.0f}) | {r['sinirda']} | {r['kaldi']} | "
                 f"{md_escape(t['sans'].replace('Rastgele tahminle şans', '').strip())} |")
    tot = sum(r["total"] for r in summary_rows)
    ta = sum(r["anlamli"] for r in summary_rows)
    ts = sum(r["sinirda"] for r in summary_rows)
    tk = sum(r["kaldi"] for r in summary_rows)
    L.append(f"| **Toplam** | | **{ta}/{tot} (%{pct(ta, tot):.0f})** | **{ts}** | **{tk}** | |")
    L.append("")
    L.append("| Seviye | Anlamlı geçiş ortalaması | Sınırda dahil geçiş ortalaması |")
    L.append("|---|---|---|")
    for l in LEVELS:
        s = level_scores[l]
        L.append(f"| {l} | %{s['anlamli']:.0f} | %{s['anlamli'] + s['sinirda']:.0f} |")
    L.append("\n![Özet](ozet_seviyeler.png)\n")

    L.append("## Test detayları\n")
    for t, res, cnt, total in tests_out:
        L.append(f"### {t['id']} · {t['level']} · {t['name']}\n")
        L.append(f"- **Ne ölçüyor:** {t['ne']}")
        L.append(f"- **Geçme koşulu:** {t['kriter']} Fark {thr:.2f}'in altındaysa sınırda sayılır.")
        L.append(f"- **Sonuç:** {cnt['anlamli']}/{total} anlamlı, {cnt['sinirda']} sınırda, {cnt['kaldi']} kaldı. {t['sans']}\n")
        if t["kind"] == "retrieval":
            L.append("| # | Soru | Doğru belge | Doğru belge skoru | En yüksek yanlış skor | Fark | Sıra | Sonuç | Modelin seçtiği belge |")
            L.append("|---|---|---|---|---|---|---|---|---|")
            for it in res["items"]:
                chosen = "" if it["rank"] == 1 else md_escape(short(it["text_c"], 60))
                L.append(f"| {it['no']} | {md_escape(it['text_a'])} | {md_escape(short(it['text_b'], 60))} | {it['sim_pos']:.3f} | "
                         f"{it['sim_neg']:.3f} | {it['margin']:+.3f} | {it['rank']} | {STATUS_MARK[it['status']]} {STATUS_TEXT[it['status']]} | {chosen} |")
        elif t["kind"] == "triplet":
            L.append("| # | Çapa cümle | Anlamdaş (+) | Tuzak (−) | Skor (+) | Skor (−) | Fark | Sonuç |")
            L.append("|---|---|---|---|---|---|---|---|")
            for it in res["items"]:
                L.append(f"| {it['no']} | {md_escape(it['text_a'])} | {md_escape(it['text_b'])} | {md_escape(it['text_c'])} | "
                         f"{it['sim_pos']:.3f} | {it['sim_neg']:.3f} | {it['margin']:+.3f} | {STATUS_MARK[it['status']]} {STATUS_TEXT[it['status']]} |")
        else:
            L.append("| Kelime | Aile | Aile içi ortalama | Diğer ailelerle ortalama | Fark | Sonuç |")
            L.append("|---|---|---|---|---|---|")
            for it in res["items"]:
                L.append(f"| {md_escape(it['text_a'])} | {md_escape(it['text_b'])} | {it['sim_pos']:.3f} | {it['sim_neg']:.3f} | "
                         f"{it['margin']:+.3f} | {STATUS_MARK[it['status']]} {STATUS_TEXT[it['status']]} |")
        L.append(f"\n![{t['id']}](isi_haritasi_{t['id']}.png)\n")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def write_csv(path, tests_out):
    cols = ["seviye", "test_id", "test_adi", "tip", "no", "metin_1", "metin_2", "metin_3",
            "skor_pozitif", "skor_negatif", "fark", "sira", "sonuc"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:      # utf-8-sig: Excel Türkçe karakterleri doğru açar
        w = csv.writer(f, delimiter=";")
        w.writerow(cols)
        for t, res, _, _ in tests_out:
            for it in res["items"]:
                w.writerow([t["level"], t["id"], t["name"], t["kind"], it["no"],
                            it["text_a"], it["text_b"], it["text_c"],
                            f"{it['sim_pos']:.4f}".replace(".", ","), f"{it['sim_neg']:.4f}".replace(".", ","),
                            f"{it['margin']:.4f}".replace(".", ","), it["rank"], STATUS_TEXT[it["status"]]])


# ---------------------------------------------------------------------------
# ANA AKIŞ
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Bilge-embedding-1B test paketi")
    ap.add_argument("--model", default=DEFAULT_MODEL,
                    help=f"Hugging Face model adı ya da yerel klasör (varsayılan {DEFAULT_MODEL})")
    ap.add_argument("--offline", action="store_true", help="yalnızca yerel dosyaları / önbelleği kullan")
    ap.add_argument("--out", default="results")
    ap.add_argument("--esik", type=float, default=DEFAULT_THRESHOLD,
                    help="anlamlı geçiş için gereken en küçük fark (varsayılan 0.05)")
    ap.add_argument("--no-prompt", action="store_true", help="benzerlik testlerinde 'sts' yönergesini kullanma")
    args = ap.parse_args()
    out, thr = args.out, args.esik

    if args.offline:
        os.environ["HF_HUB_OFFLINE"] = "1"     # kütüphaneler içe aktarılmadan önce ayarlanmalı

    import torch
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    dtype_name = "bfloat16" if device == "cuda" else "float32"
    print(f"Cihaz: {device} | Hassasiyet: {dtype_name} | Eşik: {thr:.2f}")
    if device == "cpu":
        print("Not: GPU bulunamadı, CPU'da çalışılıyor (daha yavaş ama sonuçlar aynı mantıkla üretilir).")

    t_start = time.time()
    try:
        model = SentenceTransformer(args.model, trust_remote_code=True, device=device,
                                    model_kwargs={"dtype": dtype})
    except OSError as e:
        print(f"\nModel yüklenemedi: {e}\n")
        print("Kontrol listesi:")
        print("  1. huggingface.co/BILGEM-AI/Bilge-embedding-1B sayfasında lisansı kabul ettin mi?")
        print("  2. 'hf auth login' ile Read yetkili token'la giriş yaptın mı?")
        print("  3. --offline kullanıyorsan model daha önce indirilmiş olmalı (ya da --model ile klasörü ver).")
        sys.exit(1)
    print(f"Model yüklendi ({time.time() - t_start:.1f} sn)\n")

    enc = Encoder(model, use_sts_prompt=not args.no_prompt)
    os.makedirs(out, exist_ok=True)

    tests_out, summary_rows = [], []
    for t in TESTS:
        res = RUNNERS[t["kind"]](enc, t, thr)
        total = len(res["items"])
        cnt = counts_of(res["items"])
        draw_heatmap(t, res, cnt, total, thr, os.path.join(out, f"isi_haritasi_{t['id']}.png"))
        tests_out.append((t, res, cnt, total))
        summary_rows.append(dict(id=t["id"], level=t["level"], name=t["name"], total=total, **cnt))
        extra = f" + {cnt['sinirda']} sınırda" if cnt["sinirda"] else ""
        print(f"[{t['level']:<7}] {t['id']}  {t['name']:<50} {cnt['anlamli']}/{total} anlamlı{extra}")

    level_scores = {}
    for l in LEVELS:
        rows = [r for r in summary_rows if r["level"] == l]
        level_scores[l] = dict(
            anlamli=float(np.mean([pct(r["anlamli"], r["total"]) for r in rows])) if rows else 0.0,
            sinirda=float(np.mean([pct(r["sinirda"], r["total"]) for r in rows])) if rows else 0.0,
        )

    print("\nSeviye ortalamaları (testlerin ortalaması):")
    for l in LEVELS:
        s_ = level_scores[l]
        print(f"  {l:<8} %{s_['anlamli']:.0f} anlamlı  (sınırda dahil %{s_['anlamli'] + s_['sinirda']:.0f})")

    gpu_gb = torch.cuda.max_memory_allocated() / 1e9 if device == "cuda" else 0.0
    meta = dict(date=datetime.datetime.now().strftime("%d.%m.%Y %H:%M"), device=device, gpu_gb=gpu_gb,
                dtype=dtype_name, model=args.model, sts=enc.use_sts_prompt, thr=thr,
                elapsed=time.time() - t_start)

    draw_summary(summary_rows, level_scores, thr, f" ({dtype_name})", os.path.join(out, "ozet_seviyeler.png"))
    write_csv(os.path.join(out, "sonuclar.csv"), tests_out)
    write_report(os.path.join(out, "rapor.md"), meta, tests_out, summary_rows, level_scores)

    print(f"\nTamamlandı ({time.time() - t_start:.1f} sn). Çıktılar: {os.path.abspath(out)}")
    print("  rapor.md, sonuclar.csv, ozet_seviyeler.png, isi_haritasi_*.png")


if __name__ == "__main__":
    main()
