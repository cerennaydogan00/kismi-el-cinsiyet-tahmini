import streamlit as st
import pandas as pd
import time
import os

# --- 1. SAYFA YAPILANDIRMASI VE GİZLİ STİLLER ---
st.set_page_config(page_title="Kısmi El Görüntülerinden Cinsiyet Tahmini", page_icon="🖐️", layout="centered")

# Arayüzü katılımcılar için temizlemek ve gereksiz araç çubuklarını gizlemek için CSS
temiz_arayuz_style = """
<style>
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
[data-testid="stToolbar"] {visibility: hidden;}
[data-testid="stDecoration"] {display: none;}
</style>
"""
st.markdown(temiz_arayuz_style, unsafe_allow_html=True)

# --- 2. GÖRSEL LİSTESİ ---
gorseller = [
    "Denek_1_1.png", "Denek_1_2.png", "Denek_1_3.png", "Denek_1_4.png",
    "Denek_2_1.png", "Denek_3_1.png", "Denek_3_2.png", "Denek_3_3.png",
    "Denek_3_4.png", "Denek_8_1.png"
]

# --- 3. OTURUM DURUMU (SESSION STATE) BAŞLANGICI ---
if "adim" not in st.session_state:
    st.session_state.adim = "giris"
if "katilimci" not in st.session_state:
    st.session_state.katilimci = {}
if "gorsel_index" not in st.session_state:
    st.session_state.gorsel_index = 0
if "sonuclar" not in st.session_state:
    st.session_state.sonuclar = []
if "gorsel_baslangic_zamani" not in st.session_state:
    st.session_state.gorsel_baslangic_zamani = 0

# ==========================================
# AŞAMA 1: KATILIMCI VE DEMOGRAFİK BİLGİLER FORMU
# ==========================================
if st.session_state.adim == "giris":
    st.title("Kısmi El Görüntülerinden Cinsiyet Tahmini: İnsan ve Makine Öğrenmesi Performanslarının Karşılaştırılması")
    st.markdown("### Katılımcı ve Demografik Bilgiler Formu")
    st.write("Lütfen aşağıdaki bilgileri eksiksiz doldurunuz.")

    with st.form("demografik_form"):
        cinsiyet = st.selectbox("Cinsiyetiniz nedir?", ["Seçiniz...", "Kadın", "Erkek", "Belirtmek istemiyorum"])
        yas = st.selectbox("Yaş aralığınız nedir?", ["Seçiniz...", "18-20", "21-25", "26-30", "31-40", "41+"])
        egitim = st.selectbox("Eğitim düzeyiniz nedir?", ["Seçiniz...", "Lise", "Lisans", "Yüksek Lisans", "Doktora"])
        meslek = st.text_input("Mesleğiniz / Bölümünüz nedir?")
        deneyim = st.selectbox("Antropoloji / İnsan Bilimleri alanında deneyiminiz var mı?", 
                                ["Seçiniz...", "Hayır, bilgim / deneyimim yok", "Temel düzeyde ilgim var", "Akademik / Profesyonel düzeyde eğitim aldım"])
        anatomi_egitimi = st.radio("Daha önce insan osteolojisi veya anatomi eğitimi aldınız mı?", ["Evet", "Hayır"])
        adli_antropoloji = st.radio("Adli antropoloji alanına aşina mısınız?", ["Evet", "Hayır, bilgim / deneyimim yok"])

        submit_button = st.form_submit_button("Teste Başla")

    if submit_button:
        if cinsiyet == "Seçiniz..." or yas == "Seçiniz..." or egitim == "Seçiniz..." or deneyim == "Seçiniz...":
            st.warning("Lütfen zorunlu alanları eksiksiz seçiniz.")
        else:
            import random
            katilimci_id = random.randint(1000, 9999)
            st.session_state.katilimci = {
                "ID": katilimci_id,
                "Cinsiyet": cinsiyet,
                "Yas": yas,
                "Eğitim": egitim,
                "Meslek": meslek,
                "Deneyim": deneyim,
                "Anatomi_Egitimi": anatomi_egitimi,
                "Adli_Antropoloji": adli_antropoloji
            }
            random.shuffle(gorseller)
            st.session_state.gorseller = gorseller
            st.session_state.gorsel_index = 0
            st.session_state.sonuclar = []
            st.session_state.adim = "test"
            st.session_state.gorsel_baslangic_zamani = time.time()
            st.rerun()

# ==========================================
# AŞAMA 2: TEST SÜRECI (GÖRSEL DEĞERLENDİRME)
# ==========================================
elif st.session_state.adim == "test":
    index = st.session_state.gorsel_index
    toplam_gorsel = len(st.session_state.gorseller)

    if index < toplam_gorsel:
        aktif_gorsel_adi = st.session_state.gorseller[index]
        st.progress((index + 1) / toplam_gorsel)
        st.write(f"Soru: {index + 1} / {toplam_gorsel}")

        # Görseli göster (ALTINDA DOSYA ADI ASLA YAZMAZ)
        if os.path.exists(aktif_gorsel_adi):
            st.image(aktif_gorsel_adi, use_container_width=True)
        else:
            st.error(f"Görsel bulunamadı: {aktif_gorsel_adi}")

        st.markdown("---")
        tahmin = st.radio("Bu el görseline dayanarak tahmininiz nedir?", ["Kadın", "Erkek"], key=f"tahmin_{index}")
        eminlik = st.select_slider(
            "Tahmininizden ne kadar eminsiniz?",
            options=["1 — Hiç emin değilim", "2 — Biraz eminim", "3 — Orta düzeyde eminim", "4 — Büyük ölçüde eminim", "5 — Tamamen eminim"],
            key=f"eminlik_{index}"
        )

        if st.button("Sonraki Görsel"):
            gecen_sure = time.time() - st.session_state.gorsel_baslangic_zamani
            
            st.session_state.sonuclar.append({
                "Katilimci_ID": st.session_state.katilimci["ID"],
                "Cinsiyet": st.session_state.katilimci["Cinsiyet"],
                "Yas": st.session_state.katilimci["Yas"],
                "Egitim": st.session_state.katilimci["Egitim"],
                "Meslek": st.session_state.katilimci["Meslek"],
                "Deneyim": st.session_state.katilimci["Deneyim"],
                "Anatomi_Egitimi": st.session_state.katilimci["Anatomi_Egitimi"],
                "Adli_Antropoloji": st.session_state.katilimci["Adli_Antropoloji"],
                "Dosya_Adi": aktif_gorsel_adi,
                "Tahmin": tahmin,
                "Eminlik_Derecesi": eminlik,
                "Tepki_Suresi_Saniye": round(gecen_sure, 3)
            })

            st.session_state.gorsel_index += 1
            st.session_state.gorsel_baslangic_zamani = time.time()
            st.rerun()
    else:
        st.session_state.adim = "tamamlandi"
        st.rerun()

# ==========================================
# AŞAMA 3: TEST TAMAMLANDI (KATILIMCI EKRANI)
# ==========================================
elif st.session_state.adim == "tamamlandi":
    st.balloons()
    st.title("Deney Tamamlandı 🎉")
    st.success("Katılımınız için çok teşekkür ederiz! Tüm verileriniz güvenle kaydedilmiştir.")

    # Verileri ortak sunucu dosyasına (tum_veriler.csv) arka planda kaydet
    if st.session_state.sonuclar:
        df_sonuclar = pd.DataFrame(st.session_state.sonuclar)
        dosya_adi = "tum_veriler.csv"
        dosya_varmi = os.path.exists(dosya_adi)
        df_sonuclar.to_csv(dosya_adi, mode='a', index=False, header=not dosya_varmi, encoding='utf-8')
        st.session_state.sonuclar = [] # Mükerrer kaydı önlemek için temizle

# ==========================================
# GİZLİ YÖNETİCİ PANELİ (Sadece senin görebileceğin alan)
# Kullanım: Linkin sonuna ?panel=yonetici yazarak giriş yaparsın.
# ==========================================
query_params = st.query_params
if query_params.get("panel") == "yonetici":
    st.markdown("---")
    st.sidebar.subheader("🔒 Gizli Araştırmacı Paneli")
    yonetici_sifresi = st.sidebar.text_input("Yönetici Şifresi", type="password")

    if yonetici_sifresi == "paleo2027":  # Şifreni buradan değiştirebilirsin
        st.sidebar.success("Giriş başarılı!")
        st.subheader("📊 Toplu Veri Paneli (Sadece Sana Görünür)")
        
        if os.path.exists("tum_veriler.csv"):
            tum_df = pd.read_csv("tum_veriler.csv")
            st.write(f"Toplam Toplanan Veri Satırı: {len(tum_df)}")
            st.dataframe(tum_df)
            
            csv_verisi = tum_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Tüm Verileri Jamovi İçin İndir (Ana CSV)",
                data=csv_verisi,
                file_name="tum_katilimcilar_jamovi_analiz.csv",
                mime="text/csv",
            )
        else:
            st.info("Henüz kayıtlı veri bulunmuyor.")