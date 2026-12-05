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
        
        dosya_adi = "tum_veriler_yan_yana.csv"
        if os.path.exists(dosya_adi):
            tum_df = pd.read_csv(dosya_adi)
            st.write(f"Toplam Katılımcı Satırı: {len(tum_df)}")
            st.dataframe(tum_df)
            
            csv_verisi = tum_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Tüm Verileri Jamovi İçin İndir (Yan Yana CSV)",
                data=csv_verisi,
                file_name="tum_katilimcilar_yan_yana_jamovi.csv",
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
    if "cevaplar" not in st.session_state:
        st.session_state.cevaplar = {}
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
                # Her katılımcı için görselleri rastgele sıralıyoruz ve bu sırayı saklıyoruz
                secilen_gorseller = gorseller.copy()
                random.shuffle(secilen_gorseller)
                st.session_state.gorseller = secilen_gorseller
                st.session_state.gorsel_index = 0
                st.session_state.cevaplar = {}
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
                    
                    # Cevapları geçici olarak hafızada (sözlükte) tutuyoruz
                    st.session_state.cevaplar[f"Gorsel_{index+1}_Dosya"] = aktif_gorsel_adi
                    st.session_state.cevaplar[f"Gorsel_{index+1}_Tahmin"] = tahmin
                    st.session_state.cevaplar[f"Gorsel_{index+1}_Eminlik"] = eminlik
                    st.session_state.cevaplar[f"Gorsel_{index+1}_Sure_Saniye"] = round(gecen_sure, 3)

                    st.session_state.gorsel_index += 1
                    st.session_state.gorsel_baslangic_zamani = time.time()
                    st.rerun()
        else:
            st.session_state.adim = "tamamlandi"
            st.rerun()

    # ------------------------------------------
    # ADIM D: TEST TAMAMLANDI VE TEK SATIR KAYIT
    # ------------------------------------------
    elif st.session_state.adim == "tamamlandi":
        st.balloons()
        st.title("Deney Tamamlandı 🎉")
        st.success("Katılımınız için çok teşekkür ederiz! Tüm verileriniz güvenle kaydedilmiştir.")

        # Katılımcı bilgilerini ve tüm görsel cevaplarını tek bir sözlükte (tek satırda) birleştiriyoruz
        tek_satir_veri = {
            "Katilimci_ID": st.session_state.katilimci["ID"],
            "Cinsiyet": st.session_state.katilimci["Cinsiyet"],
            "Yas": st.session_state.katilimci["Yas"],
            "Eğitim": st.session_state.katilimci["Eğitim"],
            "Meslek": st.session_state.katilimci["Meslek"],
            "Deneyim": st.session_state.katilimci["Deneyim"],
            "Anatomi_Egitimi": st.session_state.katilimci["Anatomi_Egitimi"],
            "Adli_Antropoloji": st.session_state.katilimci["Adli_Antropoloji"]
        }
        
        # Tüm görsel cevaplarını yan yana ekliyoruz
        tek_satir_veri.update(st.session_state.cevaplar)

        # CSV dosyasına tek satır olarak ekleme (Eğer dosya yoksa başlıklarla birlikte oluşturulur)
        dosya_adi = "tum_veriler_yan_yana.csv"
        df_tek = pd.DataFrame([tek_satir_veri])
        dosya_varmi = os.path.exists(dosya_adi)
        df_tek.to_csv(dosya_adi, mode='a', index=False, header=not dosya_varmi, encoding='utf-8')
        
        # Tekrar çalışmalarda mükerrer kayıt olmaması için sonuçları sıfırlıyoruz
        st.session_state.cevaplar = {}