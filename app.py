import streamlit as st
import pandas as pd
import time
import os
import random

# --- 1. SAYFA YAPILANDIRMASI VE GİZLİ STİLLER ---
st.set_page_config(page_title="Kısmi El Görüntülerinden Cinsiyet Tahmini", page_icon="🖐️", layout="centered")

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

# --- 3. URL KONTROLÜ: YÖNETİCİ Mİ, KATILIMCI MI? ---
query_params = st.query_params
yonetici_modu = query_params.get("panel") == "yonetici"

# ==========================================
# GİZLİ YÖNETİCİ PANELİ
# ==========================================
if yonetici_modu:
    st.title("🔒 Gizli Araştırmacı / Yönetici Paneli")
    st.markdown("Bu alan yalnızca araştırmacıya özeldir.")
    
    yonetici_sifresi = st.text_input("Yönetici Şifresini Giriniz", type="password")
    
    if yonetici_sifresi == "NS2027":
        st.success("Giriş başarılı! Toplanan veriler aşağıdadır:")
        
        dosya_adi = "tum_veriler.csv"
        if os.path.exists(dosya_adi):
            tum_df = pd.read_csv(dosya_adi)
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
            st.info("Henüz sisteme kaydedilmiş veri bulunmuyor.")
    elif yonetici_sifresi != "":
        st.error("Hatalı şifre!")

# ==========================================
# NORMAL KATILIMCI AKIŞI
# ==========================================
else:
    if "adim" not in st.session_state:
        st.session_state.adim = "onam"
    if "katilimci" not in st.session_state:
        st.session_state.katilimci = {}
    if "gorsel_index" not in st.session_state:
        st.session_state.gorsel_index = 0
    if "sonuclar" not in st.session_state:
        st.session_state.sonuclar = []
    if "gorsel_baslangic_zamani" not in st.session_state:
        st.session_state.gorsel_baslangic_zamani = 0

    # ------------------------------------------
    # ADIM A: ONAM FORMU
    # ------------------------------------------
    if st.session_state.adim == "onam":
        st.title("Kısmi El Görüntülerinden Cinsiyet Tahmini: İnsan ve Makine Öğrenmesi Performanslarının Karşılaştırılması")
        st.markdown("### 📋 Gönüllü Katılım ve Onam Formu")
        
        st.markdown("""
        Bu çalışmanın amacı, kısmi el görüntülerinden biyolojik cinsiyet tahminini değerlendirmek; insan gözlemciler ve makine öğrenmesi modellerinin performanslarını karşılaştırarak adli antropolojik kimliklendirme süreçlerindeki potansiyelini ortaya koymaktır.
        
        * **Katılım Tamamen Gönüllüdür:** Çalışmaya katılımda bulunmak tamamen sizin iradenize bağlıdır. İstediğiniz an herhangi bir gerekçe göstermeksizin çalışmadan çekilebilirsiniz.
        * **Gizlilik ve Veri Güvenliği:** Toplanan veriler yalnızca akademik analizler için kullanılacak, kimlik bilgileriniz kesinlikle gizli tutulacaktır.
        
        Yukarıdaki bilgileri okudum, anladım ve bu çalışmaya gönüllü olarak katılmayı kabul ediyorum.
        """)
        
        if st.button("Okudum, Onaylıyorum ve Devam Et"):
            st.session_state.adim = "giris"
            st.rerun()

    # ------------------------------------------
    # ADIM B: DEMOGRAFİK BİLGİLER
    # ------------------------------------------
    elif st.session_state.adim == "giris":
        st.title("Kısmi El Görüntülerinden Cinsiyet Tahmini")
        st.markdown("### Katılımcı ve Demografik Bilgiler Formu")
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

            submit_button = st.form_submit_button("Teste Başla")

        if submit_button:
            if None in [cinsiyet, yas_araligi, egitim, meslek, deneyim, anatomi, adli_antropoloji]:
                st.warning("Lütfen tüm zorunlu soruları eksiksiz yanıtlayınız.")
            else:
                katilimci_id = random.randint(1000, 9999)
                st.session_state.katilimci = {
                    "ID": katilimci_id,
                    "Cinsiyet": cinsiyet,
                    "Yas": yas_araligi,
                    "Eğitim": egitim,
                    "Meslek": f"{meslek} ({meslek_diger})" if meslek == "Diğer" and meslek_diger else meslek,
                    "Deneyim": deneyim,
                    "Anatomi_Egitimi": anatomi,
                    "Adli_Antropoloji": adli_antropoloji
                }
                random.shuffle(gorseller)
                st.session_state.gorseller = gorseller
                st.session_state.gorsel_index = 0
                st.session_state.sonuclar = []
                st.session_state.adim = "test"
                st.session_state.gorsel_baslangic_zamani = time.time()
                st.rerun()

    # ------------------------------------------
    # ADIM C: TEST SÜRECİ
    # ------------------------------------------
    elif st.session_state.adim == "test":
        index = st.session_state.gorsel_index
        toplam_gorsel = len(st.session_state.gorseller)

        if index < toplam_gorsel:
            aktif_gorsel_adi = st.session_state.gorseller[index]
            st.progress((index + 1) / toplam_gorsel)
            st.write(f"Soru: {index + 1} / {toplam_gorsel}")

            if os.path.exists(aktif_gorsel_adi):
                st.image(aktif_gorsel_adi, use_container_width=True)
            else:
                st.error(f"Görsel bulunamadı: {aktif_gorsel_adi}")

            st.markdown("---")
            tahmin = st.radio("Bu el görseline dayanarak tahmininiz nedir?", ["Kadın", "Erkek"], index=None, key=f"tahmin_{index}")
            
            # Eminlik derecesi radyo butonuna dönüştürüldü
            eminlik = st.radio(
                "Tahmininizden ne kadar eminsiniz?",
                options=["1 — Hiç emin değilim", "2 — Biraz eminim", "3 — Orta düzeyde eminim", "4 — Büyük ölçüde eminim", "5 — Tamamen eminim"],
                index=None,
                key=f"eminlik_{index}"
            )

            if st.button("Sonraki Görsel"):
                if tahmin is None or eminlik is None:
                    st.warning("Lütfen ilerlemeden önce tahmininizi ve eminlik derecesini seçiniz.")
                else:
                    gecen_sure = time.time() - st.session_state.gorsel_baslangic_zamani
                    
                    st.session_state.sonuclar.append({
                        "Katilimci_ID": st.session_state.katilimci["ID"],
                        "Cinsiyet": st.session_state.katilimci["Cinsiyet"],
                        "Yas": st.session_state.katilimci["Yas"],
                        "Eğitim": st.session_state.katilimci["Eğitim"],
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

    # ------------------------------------------
    # ADIM D: TEST TAMAMLANDI
    # ------------------------------------------
    elif st.session_state.adim == "tamamlandi":
        st.balloons()
        st.title("Deney Tamamlandı 🎉")
        st.success("Katılımınız için çok teşekkür ederiz! Tüm verileriniz güvenle kaydedilmiştir.")

        if st.session_state.sonuclar:
            df_sonuclar = pd.DataFrame(st.session_state.sonuclar)
            dosya_adi = "tum_veriler.csv"
            dosya_varmi = os.path.exists(dosya_adi)
            df_sonuclar.to_csv(dosya_adi, mode='a', index=False, header=not dosya_varmi, encoding='utf-8')
            st.session_state.sonuclar = []