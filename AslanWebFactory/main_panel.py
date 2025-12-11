import streamlit as st
import json
import os
import webbrowser
import time
from factory_engine import builder
from factory_engine import git_manager 

# --- SAYFA AYARLARI (Geniş Mod) ---
st.set_page_config(
    page_title="Aslan Factory v3.0",
    page_icon="🦁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- MODERN PANEL TASARIMI (CSS) ---
st.markdown("""
<style>
    /* Genel Tema */
    .stApp { background-color: #0e1117; }
    
    /* Sidebar Stili */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    
    /* Butonlar */
    .stButton>button {
        width: 100%;
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Başarı Mesajları */
    .success-box {
        padding: 1rem;
        background-color: #0d1117;
        border: 1px solid #238636;
        border-radius: 6px;
        color: #238636;
        text-align: center;
        margin-top: 10px;
    }
    
    /* Sekme Başlıkları */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #0e1117;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #161b22;
        border-radius: 4px;
        border: 1px solid #30363d;
        color: #c9d1d9;
    }
    .stTabs [aria-selected="true"] {
        background-color: #238636 !important;
        color: white !important;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

# --- CONFIG YÖNETİMİ ---
config_path = 'config.json'
def load_config():
    with open(config_path, 'r', encoding='utf-8') as f: return json.load(f)
def save_config(data):
    with open(config_path, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=2)

try: config = load_config()
except: st.error("⚠️ Config dosyası okunamadı!"); st.stop()

# ================= SOL MENÜ (SIDEBAR - AKSİYON MERKEZİ) =================
with st.sidebar:
    st.image("assets_pool/logo.png", width=100) # Eğer logo varsa gösterir
    st.title("🦁 KONTROL PANELİ")
    st.markdown("---")
    
    # 1. Proje Durumu
    st.caption("PROJE BİLGİLERİ")
    project_name = st.text_input("Proje Adı", value=config['project_settings']['project_name'])
    output_folder = st.text_input("Klasör Adı", value=config['project_settings']['output_folder'])
    
    st.markdown("---")
    
    # 2. AKSİYON BUTONLARI (En Önemlileri)
    st.caption("ÜRETİM HATTI")
    
    # BUTON: KAYDET & OLUŞTUR
    if st.button("💾 AYARLARI KAYDET & SİTEYİ BAS", type="primary"):
        # Config nesnesini güncelle (Aşağıdaki tablardan gelen veriler session_state'de tutulur veya anlık alınır)
        # Not: Streamlit'te widgetlar otomatik güncellenir, burada sadece save_config çağıracağız.
        # Ancak değişkenleri scope içinde yakalamamız lazım.
        # Bu yüzden butonun işlevini en sonda tanımlayacağız veya session state kullanacağız.
        pass # Mantığı aşağıda kuralım
        
    # BUTON: ÖNİZLE
    if st.button("👁️ CANLI ÖNİZLEME (Chrome)"):
        output_file = os.path.abspath(os.path.join("output", "index.html"))
        webbrowser.open('file://' + output_file)
        
    st.markdown("---")
    
    # 3. YAYIN
    st.caption("DAĞITIM")
    github_repo = st.text_input("GitHub Repo Linki", value=config['project_settings']['github_repo'], placeholder="https://github.com/...")
    
    if st.button("🚀 GITHUB'A GÖNDER (YAYINLA)"):
        if not github_repo:
            st.error("Önce Repo Linki Gir!")
        else:
            with st.spinner('Roket ateşleniyor... 🚀'):
                base_dir = os.path.dirname(os.path.abspath(__file__))
                output_path = os.path.join(base_dir, 'output')
                if git_manager.push_site(github_repo, output_path):
                    st.balloons()
                    st.success("SİTE YAYINDA!")
                else:
                    st.error("Yayın hatası. Terminali kontrol et.")

# ================= ANA EKRAN (SEKMELER) =================

st.header(f"Proje: {project_name}")

# Sekmeleri Oluştur
tab_design, tab_content, tab_seo, tab_media = st.tabs([
    "🎨 Tasarım & Tema", 
    "📝 İçerik & İletişim", 
    "🔎 SEO & Sosyal", 
    "📸 Medya & Galeri"
])

# --- TAB 1: TASARIM ---
with tab_design:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Renkler & Stil")
        primary_color = st.color_picker("Ana Marka Rengi", value=config['design']['primary_color'])
        dark_mode = st.toggle("🌙 Karanlık Mod (Dark Mode)", value=config['design'].get('dark_mode', False))
        
        # Font
        font_opts = ["Roboto", "Poppins", "Montserrat", "Open Sans"]
        curr_font = config['design'].get('font_family', 'Roboto')
        font_family = st.selectbox("Yazı Tipi", font_opts, index=font_opts.index(curr_font) if curr_font in font_opts else 0)
        
        # Radius
        rad_opts = {"Keskin (0px)": "0px", "Hafif (4px)": "4px", "Standart (8px)": "8px", "Oval (20px)": "20px"}
        curr_rad = config['design'].get('border_radius', '8px')
        rad_key = [k for k, v in rad_opts.items() if v == curr_rad]
        sel_rad_label = st.select_slider("Köşeler", list(rad_opts.keys()), value=rad_key[0] if rad_key else "Standart (8px)")
        border_radius = rad_opts[sel_rad_label]

    with col2:
        st.subheader("Bileşen Varyasyonları")
        
        # Navbar
        nav_opts = {"v1": "Klasik Menü", "v2": "Hamburger Menü"}
        curr_nav = config['design'].get('navbar_type', 'v1')
        sel_nav = st.selectbox("Menü Tipi", list(nav_opts.values()), index=list(nav_opts.keys()).index(curr_nav))
        navbar_code = [k for k, v in nav_opts.items() if v == sel_nav][0]

        # Hero
        hero_opts = {"v1": "Slider (Resim)", "v2": "Video (Canlı)"}
        curr_hero = config['design'].get('hero_type', 'v1')
        sel_hero = st.selectbox("Vitrin Tipi", list(hero_opts.values()), index=list(hero_opts.keys()).index(curr_hero))
        hero_code = [k for k, v in hero_opts.items() if v == sel_hero][0]

        # Services
        srv_opts = {"v1": "Kutu (Grid)", "v2": "Liste (Detaylı)"}
        curr_srv = config['design'].get('services_type', 'v1')
        sel_srv = st.selectbox("Hizmetler Tipi", list(srv_opts.values()), index=list(srv_opts.keys()).index(curr_srv))
        services_code = [k for k, v in srv_opts.items() if v == sel_srv][0]

        # Footer
        ftr_opts = {"v1": "Sade", "v2": "Haritalı & Geniş"}
        curr_ftr = config['design'].get('footer_type', 'v1')
        sel_ftr = st.selectbox("Footer Tipi", list(ftr_opts.values()), index=list(ftr_opts.keys()).index(curr_ftr))
        footer_code = [k for k, v in ftr_opts.items() if v == sel_ftr][0]
        
        # Ekstralar
        aslan_sig = st.checkbox("Geliştirici İmzası Göster", value=config['features']['aslan_medya_signature'])

# --- TAB 2: İÇERİK ---
with tab_content:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("İletişim Bilgileri")
        phone = st.text_input("Telefon", value=config['content']['phone'])
        email = st.text_input("E-Posta", value=config['content'].get('email', ''))
        address = st.text_area("Adres (Harita buna göre çıkar)", value=config['content']['address'], height=100)
    
    with c2:
        st.subheader("Alt Sayfalar")
        st.info("ℹ️ Şu an 'Hakkımızda' ve 'Vizyon' sayfaları otomatiktir. İçerikleri config.json'dan çekilir.")
        st.json(config.get('pages', [])) # Şimdilik sadece gösterelim, ileride editör ekleriz.

# --- TAB 3: SEO & SOSYAL ---
with tab_seo:
    s1, s2 = st.columns(2)
    with s1:
        st.subheader("Google Ayarları (SEO)")
        seo_title = st.text_input("Başlık Eki", value=config['seo']['title_suffix'])
        seo_desc = st.text_area("Site Açıklaması", value=config['seo']['description'])
        seo_keys = st.text_area("Anahtar Kelimeler", value=config['seo']['keywords'])
        ga_id = st.text_input("Google Analytics ID", value=config['seo']['google_analytics_id'])
    
    with s2:
        st.subheader("Sosyal Medya")
        fb_link = st.text_input("Facebook", value=config['social']['facebook'])
        ig_link = st.text_input("Instagram", value=config['social']['instagram'])
        tw_link = st.text_input("Twitter (X)", value=config['social']['twitter'])

# --- TAB 4: MEDYA ---
with tab_media:
    st.info("📸 Galeri ve Slider resimlerini 'assets_pool' klasörüne atın. Otomatik algılanır.")
    
    # Klasördeki resimleri listele
    assets_dir = "assets_pool"
    if os.path.exists(assets_dir):
        files = [f for f in os.listdir(assets_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.mp4'))]
        st.write(f"📂 Depodaki Dosyalar ({len(files)} adet):")
        
        # Küçük bir galeri önizlemesi
        cols = st.columns(6)
        for i, file in enumerate(files):
            with cols[i % 6]:
                try:
                    st.image(os.path.join(assets_dir, file), caption=file, use_container_width=True)
                except:
                    st.caption(f"📹 {file}") # Video ise

# ================= KAYDETME MANTIĞI (SIDEBAR BUTONU İÇİN) =================
# Streamlit yukarıdan aşağı çalışır. Sidebar'daki buton basıldıysa, buradaki güncel değişkenleri alıp kaydederiz.

# Not: Sidebar'daki butonu bir formun parçası yapmadığımız için, sayfadaki son değerleri almak adına
# Session State veya config sözlüğünü burada güncelleyip kaydetmemiz lazım.
# En temiz yöntem: Butona basıldığında yukarıdaki değişkenleri toplayıp kaydetmek.

# Ancak sidebar kodu yukarıda kaldı. Streamlit'in trick'i:
# Sidebar butonunu en sonda kontrol edemeyiz ama sidebar içindeki if bloğunda işlem yapabiliriz.
# FAKAT değişkenler o sırada henüz tanımlanmamıştı.
# BU YÜZDEN: En iyi pratik, tüm değişkenleri topladıktan sonra tek bir "KAYDET" butonu koymaktır.
# Ya da Sidebar'a koyduysak, o butona basıldığında rerun yapıp değerleri almasını sağlamalıyız.

# ÇÖZÜM: Karmaşıklığı önlemek için "KAYDET" butonunu ANA EKRANIN EN ALTINA da koyalım veya
# Sidebar butonunu kullanmak için st.session_state kullanmamız gerekir.
# Şimdilik basitlik adına:

st.markdown("---")
if st.button("💾 TÜM AYARLARI KAYDET VE SİTEYİ OLUŞTUR", type="primary", use_container_width=True):
    # 1. Config objesini güncelle
    new_conf = config.copy()
    new_conf['project_settings'].update({'project_name': project_name, 'github_repo': github_repo, 'output_folder': output_folder})
    
    new_conf['design'].update({
        'primary_color': primary_color,
        'dark_mode': dark_mode,
        'font_family': font_family,
        'border_radius': border_radius,
        'navbar_type': navbar_code,
        'hero_type': hero_code,
        'services_type': services_code,
        'footer_type': footer_code
    })
    
    new_conf['content'].update({'phone': phone, 'address': address, 'email': email})
    new_conf['features'].update({'show_map': True, 'aslan_medya_signature': aslan_sig})
    
    new_conf['seo'].update({
        'title_suffix': seo_title, 'description': seo_desc, 'keywords': seo_keys, 'google_analytics_id': ga_id
    })
    
    new_conf['social'].update({'facebook': fb_link, 'instagram': ig_link, 'twitter': tw_link})

    # 2. Kaydet
    save_config(new_conf)
    
    # 3. Motoru Çalıştır
    try:
        builder.build_site()
        st.success("✅ SİTE BAŞARIYLA OLUŞTURULDU! (Sol menüden önizleyebilirsiniz)")
        time.sleep(1) # Kullanıcı mesajı görsün
    except Exception as e:
        st.error(f"Hata: {e}")