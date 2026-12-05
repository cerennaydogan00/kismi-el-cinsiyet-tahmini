import streamlit as st
import pandas as pd
import os
import time
import random

# ==========================================
# ⚙️ PROJE AYARLARI VE BAŞLIK BLOĞU
# ==========================================
CONFIG = {
    "BASLIK": "Kısmi El Görüntülerinden Cinsiyet Tahmini: İnsan ve Makine Öğrenmesi Performanslarının Karşılaştırılması",
    "GORSEL_KLASORU": ""  # Fotoğraflar doğrudan ana klasörde
}

# Sayfa Yapılandırması
st.set_page_config(page_title="Kısmi El Görüntülerinden Cinsiyet Tahmini", page_icon="🦴", layout="centered")

# Oturum Durumu (State) Yönetimi
if "adim" not in st.session_state:
    st.session_state.adim = "onay"  # "onay", "demografi", "deney", "tamamlandi"
if "katilimci" not in st.session_state:
    st.session_state.katilimci = {}
if "sonuclar" not in st.session_state:
    st.session_state.sonuclar = []

# ==========================================
# 1.AŞAMA: GÖNÜLLÜ ONAY FORMU (EN BAŞTA)
# ==========================================
if st.session_state.adim == "onay":
    st.title(CONFIG["BASLIK"])
    st.markdown("---")
    
    st.subheader("Gönüllü Bilgilendirme ve Onay Formu")
    
    st.write(
        "Bu çalışmanın amacı, kısmi el görüntülerinden biyolojik cinsiyet tahmininin yapılabilirliğini "
        "değerlendirmek ve insan katılımcılar ile makine öğrenmesi modellerinin cinsiyet tahminindeki performanslarını karşılaştırmaktır."
    )
    st.write(
        "Çalışmaya katılım tamamen gönüllülük esasına dayalıdır ve uygulama ortalama 10-15 dakika sürmektedir. "
        "Değerlendirme süresince karar verme süreleriniz milisaniye hassasiyetinde kaydedilecektir. "
        "Katılımınız, antropoloji literatürüne ve bilimsel araştırmalara değerli bir katkı sağlayacaktır."
    )
    st.markdown("---")
    
    with st.form(key="onay_formu"):
        onay_1 = st.checkbox(
            "Yukarıdaki bilgilendirme metnini okudum; bu araştırmanın amacını, kapsamını ve veri toplama süreçlerini anladım. "
            "Bu koşullar altında çalışmaya gönüllü olarak katılmayı onaylıyorum ve 18 yaşın üzerindeyim."
        )
        
        submit_onay = st.form_submit_button("Onaylıyorum ve Demografik Bilgilere Geç", type="primary")
        
        if submit_onay:
            if onay_1:
                st.session_state.adim = "demografi"
                st.rerun()
            else:
                st.warning("Lütfen deneye devam edebilmek için onay kutucuğunu işaretleyin.")

# ==========================================
# 2.AŞAMA: DEMOGRAFİK BİLGİLER FORMU (İSİMSİZ)
# ==========================================
elif st.session_state.adim == "demografi":
    st.title(CONFIG["BASLIK"])
    st.markdown("---")
    
    st.subheader("Katılımcı ve Demografik Bilgiler Formu")
    st.write("Lütfen aşağıdaki bilgileri eksiksiz doldurunuz.")
    
    with st.form(key="detayli_demografi_formu"):
        cinsiyet = st.radio("Cinsiyetiniz nedir?", ["Kadın", "Erkek"], index=None)
        
        yas_araligi = st.radio(
            "Yaş aralığınız nedir?",
            ["18-20", "21-25", "26-30", "31-35", "36-40", "41-45", "46-50", "51-55", "56-60", "61-70", "71+"],
            index=None
        )
        
        egitim = st.radio(
            "Eğitim Düzeyi:",
            ["Lise", "Lisans", "Yüksek Lisans", "Doktora / Uzmanlık"],
            index=None
        )
        
        meslek = st.radio(
            "Mesleğiniz:",
            [
                "Öğrenci", "Memur / Kamu Çalışanı", "Sağlık Çalışanı / Sağlık Personeli",
                "Eğitimci / Akademisyen / Öğretmen", "Kolluk Kuvveti / Güvenlik Personeli",
                "Güzellik Uzmanı / Sektör Çalışanı", "Serbest Meslek / Esnaf",
                "Ev Hanımı", "Çalışmıyor / İş Ararıyor", "Diğer"
            ],
            index=None
        )
        meslek_diger = st.text_input("Eğer mesleğiniz 'Diğer' ise belirtiniz (İsteğe bağlı):")
        
        deneyim = st.radio(
            "Mesleğinizdeki çalışma / deneyim süreniz nedir?",
            ["Çalışmıyor / Öğrenci", "1 yıldan az", "1-5 yıl", "6-10 yıl", "11-15 yıl", "16 yıl ve üzeri"],
            index=None
        )
        
        anatomi = st.radio(
            "Daha önce herhangi bir düzeyde anatomi eğitimi aldınız mı?",
            [
                "Hayır, anatomi eğitimi almadım",
                "Evet, lisans düzeyinde anatomi dersi aldım",
                "Evet, lisansüstü veya ileri düzeyde anatomi eğitimi aldım"
            ],
            index=None
        )
        
        adli_antropoloji = st.radio(
            "Adli antropoloji veya iskelet/vücut parçalarından biyolojik kimliklendirme konusunda deneyiminiz var mı?",
            [
                "Hayır, bilgim / deneyimim yok",
                "Yalnızca teorik düzeyde bilgim var",
                "Uygulamalı / akademik deneyimim var"
            ],
            index=None
        )
        
        submit_demografi = st.form_submit_button("Bilgileri Kaydet ve Deneye Başla", type="primary")
        
        if submit_demografi:
            if (
                cinsiyet 
                and yas_araligi 
                and egitim 
                and meslek 
                and deneyim 
                and anatomi 
                and adli_antropoloji
            ):
                otomatik_id = f"Katilimci_{int(time.time())}_{random.randint(100, 999)}"
                
                st.session_state.katilimci = {
                    "ID": otomatik_id,
                    "Cinsiyet": cinsiyet,
                    "Yas_Araligi": yas_araligi,
                    "Egitim": egitim,
                    "Meslek": meslek + (f" ({meslek_diger})" if meslek == "Diğer" and meslek_diger else ""),
                    "Deneyim": deneyim,
                    "Anatomi_Egitimi": anatomi,
                    "Adli_Antropoloji": adli_antropoloji
                }
                st.session_state.adim = "deney"
                st.session_state.gorsel_baslangic_zamani = time.time()
                st.rerun()
            else:
                st.warning("Lütfen **tüm demografik soruları** yanıtlayınız.")

# ==========================================
# 3.AŞAMA: DENEY AKIŞI (İDEAL BOYUTTA GÖRSELLER + SÜRE ÖLÇÜMÜ)
# ==========================================
elif st.session_state.adim == "deney":
    st.title(CONFIG["BASLIK"])
    st.markdown("---")
    
    gorsel_listesi = [
        "Denek_1_1.png",
        "Denek_1_2.png",
        "Denek_1_3.png",
        "Denek_1_4.png",
        "Denek_2_1.png",
        "Denek_3_1.png",
        "Denek_3_2.png",
        "Denek_3_3.png",
        "Denek_3_4.png",
        "Denek_8_1.png"
    ]
    
    toplam_gorsel = len(gorsel_listesi)
    if "gorsel_index" not in st.session_state:
        st.session_state.gorsel_index = 0
        
    idx = st.session_state.gorsel_index
    
    if idx < toplam_gorsel:
        aktif_gorsel_adi = gorsel_listesi[idx]
        st.subheader(f"Görsel {idx + 1} / {toplam_gorsel}")
        
        tam_dosya_yolu = os.path.join(CONFIG["GORSEL_KLASORU"], aktif_gorsel_adi)
        if os.path.exists(tam_dosya_yolu):
            # Görsel boyutu ideal ölçüye (450 piksel) getirildi
            st.image(tam_dosya_yolu, width=450, caption=f"Numune Kodu: {aktif_gorsel_adi}")
        else:
            st.error(f"Görsel bulunamadı: {aktif_gorsel_adi} (Lütfen dosya adını ve konumunu kontrol edin.)")
            
        st.markdown("---")
        
        with st.form(key=f"form_{idx}"):
            st.write("**Görüntüdeki elin ait olduğu bireyin biyolojik cinsiyetinin ne olduğunu düşünüyorsunuz?**")
            tahmin = st.radio("Cinsiyet Tahmini:", ["Kadın", "Erkek"], index=None, key=f"tahmin_{idx}")
            
            eminlik = st.radio(
                "Tahmininizden ne kadar eminsiniz?",
                [
                    "1 — Hiç emin değilim",
                    "2 — Biraz eminim",
                    "3 — Orta düzeyde eminim",
                    "4 — Büyük ölçüde eminim",
                    "5 — Tamamen eminim"
                ],
                index=None,
                key=f"eminlik_{idx}"
            )
            
            submit_btn = st.form_submit_button("Sonraki Görsel / Kaydet")
            
            if submit_btn:
                if tahmin and eminlik:
                    gecen_sure = round(time.time() - st.session_state.gorsel_baslangic_zamani, 3)
                    
                    st.session_state.sonuclar.append({
                        "Katilimci_ID": st.session_state.katilimci["ID"],
                        "Demografik_Cinsiyet": st.session_state.katilimci["Cinsiyet"],
                        "Yas_Araligi": st.session_state.katilimci["Yas_Araligi"],
                        "Egitim": st.session_state.katilimci["Egitim"],
                        "Meslek": st.session_state.katilimci["Meslek"],
                        "Deneyim": st.session_state.katilimci["Deneyim"],
                        "Anatomi_Egitimi": st.session_state.katilimci["Anatomi_Egitimi"],
                        "Adli_Antropoloji": st.session_state.katilimci["Adli_Antropoloji"],
                        "Dosya_Adi": aktif_gorsel_adi,
                        "Tahmin": tahmin,
                        "Eminlik_Derecesi": eminlik,
                        "Tepki_Suresi_Saniye": gecen_sure
                    })
                    
                    st.session_state.gorsel_index += 1
                    st.session_state.gorsel_baslangic_zamani = time.time()
                    st.rerun()
                else:
                    st.warning("Lütfen hem cinsiyet tahmini yapın hem de eminlik derecesini seçin.")
    else:
        st.session_state.adim = "tamamlandi"
        st.rerun()

# ==========================================
# 4.AŞAMA: DENEY TAMAMLANDI VE VERİ ÇIKTISI
# ==========================================
elif st.session_state.adim == "tamamlandi":
    st.balloons()
    st.title("Deney Tamamlandı 🎉")
    st.success("Katılımınız için çok teşekkür ederiz! Tüm verileriniz güvenle kaydedilmiştir.")
    
    # Katılımcının verilerini arka planda ortak sunucu dosyasına (tum_veriler.csv) kaydet
    if st.session_state.sonuclar:
        df_sonuclar = pd.DataFrame(st.session_state.sonuclar)
        import os
        dosya_adi = "tum_veriler.csv"
        dosya_varmi = os.path.exists(dosya_adi)
        df_sonuclar.to_csv(dosya_adi, mode='a', index=False, header=not dosya_varmi, encoding='utf-8')
        st.session_state.sonuclar = [] # Mükerrer kaydı önlemek için temizle

# --- GİZLİ YÖNETİCİ PANELİ (Sadece sol menüden şifreyle açılır) ---
st.sidebar.markdown("---")
st.sidebar.subheader("🔒 Araştırmacı Girişi")
yonetici_sifresi = st.sidebar.text_input("Yönetici Şifresi", type="password")

if yonetici_sifresi == "NS2027":
    st.sidebar.success("Giriş başarılı!")
    st.subheader("📊 Yönetici Veri Paneli")
    import os
    if os.path.exists("tum_veriler.csv"):
        tum_df = pd.read_csv("tum_veriler.csv")
        st.write(f"Toplam Toplanan Veri Satırı: {len(tum_df)}")
        st.dataframe(tum_df)
        
        csv_verisi = tum_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Tüm Verileri SPSS İçin İndir (Ana CSV)",
            data=csv_verisi,
            file_name="tum_katilimcilar_spss_analiz.csv",
            mime="text/csv",
        )
    else:
        st.info("Henüz kayıtlı veri bulunmuyor.")