import os
import json
import shutil
import datetime
from jinja2 import Environment, FileSystemLoader

def build_site():
    print("--- ASLAN MEDYA FABRİKASI V2.5: SEO MASTER ---")

    # 1. YOL TANIMLAMALARI
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    blueprints_dir = os.path.join(base_dir, 'blueprints')
    output_dir = os.path.join(base_dir, 'output')
    config_path = os.path.join(base_dir, 'config.json')
    assets_pool_dir = os.path.join(base_dir, 'assets_pool')

    # 2. AYARLARI OKU
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("HATA: config.json dosyası bulunamadı!")
        return

    # --- GALERİ TARAMA ---
    gallery_images = []
    if os.path.exists(assets_pool_dir):
        for f in os.listdir(assets_pool_dir):
            if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                if "slider" not in f and "logo" not in f and "favicon" not in f:
                    gallery_images.append(f)

    # 3. VERİ HAVUZU
    context = {
        **config['project_settings'],
        **config['design'],
        **config['content'],
        'features': config['features'], 
        'seo': config.get('seo', {}),
        'social': config.get('social', {}),
        'hero_title': "Güvenli ve Hızlı Taşımacılık",
        'hero_subtitle': "Şehir içi ve Şehirler arası profesyonel nakliyat.",
        'whatsapp_number': config['content']['phone'].replace(" ", ""),
        'gallery_images': gallery_images
    }

    # SMART INJECTOR
    city_guess = config['content']['address'].split(',')[-1].strip()
    def process_content(text):
        if not isinstance(text, str): return text
        return text.replace("{city}", city_guess)\
                   .replace("{company}", config['content']['company_name'])\
                   .replace("{phone}", config['content']['phone'])

    # 4. TEMİZLİK & KLASÖRLER
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    os.makedirs(os.path.join(output_dir, 'assets', 'css'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'assets', 'img'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'assets', 'js'), exist_ok=True)

    # 5. JINJA2 RENDER
    env = Environment(loader=FileSystemLoader(blueprints_dir))
    
    # URL Listesi (Sitemap için)
    generated_urls = ['index.html']

    # A) ANA SAYFA
    template_index = env.get_template('index.html')
    rendered_index = template_index.render(context)
    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(rendered_index)

    # B) ALT SAYFALAR
    pages = config.get('pages', [])
    template_page = env.get_template('page.html')
    for page in pages:
        page_context = context.copy()
        page_context['page_title'] = page['title']
        page_context['page_content'] = process_content(page['content'])
        filename = page['filename'] + '.html'
        
        # Listeye ekle
        generated_urls.append(filename)
        
        rendered_page = template_page.render(page_context)
        with open(os.path.join(output_dir, filename), 'w', encoding='utf-8') as f:
            f.write(rendered_page)

    # 6. CSS RENDER
    css_template = env.get_template('css/style.css')
    rendered_css = css_template.render(context)
    with open(os.path.join(output_dir, 'assets', 'css', 'style.css'), 'w', encoding='utf-8') as f:
        f.write(rendered_css)

    # 7. MEDYA TRANSFERİ
    if os.path.exists(assets_pool_dir):
        for item in os.listdir(assets_pool_dir):
            s = os.path.join(assets_pool_dir, item)
            d = os.path.join(output_dir, 'assets', 'img', item)
            if os.path.isfile(s):
                shutil.copy2(s, d)
        
        # Favicon Otomasyonu
        favicon_dest = os.path.join(output_dir, 'assets', 'img', 'favicon.png')
        logo_source = os.path.join(assets_pool_dir, 'logo.png')
        if not os.path.exists(favicon_dest) and os.path.exists(logo_source):
            shutil.copy2(logo_source, favicon_dest)

    # JS Dosyası
    with open(os.path.join(output_dir, 'assets', 'js', 'main.js'), 'w') as f:
        f.write("// Aslan Medya Factory JS")

    # --- 8. SEO OTOMASYONU (SITEMAP & ROBOTS) ---
    
    # Domain adresi (GitHub Pages varsayımıyla veya config'den alınabilir)
    # Şimdilik örnek bir domain formatı kullanıyoruz, kullanıcı CNAME eklerse değişir.
    repo_url = config['project_settings']['github_repo']
    if repo_url:
        # https://github.com/kullanici/repo.git -> kullanici.github.io/repo
        try:
            user_part = repo_url.split('github.com/')[-1].split('/')[0]
            repo_part = repo_url.split('/')[-1].replace('.git', '')
            base_url = f"https://{user_part}.github.io/{repo_part}/"
        except:
            base_url = "https://www.ornek-site.com/"
    else:
        base_url = "https://www.ornek-site.com/"

    # SITEMAP.XML OLUŞTUR
    sitemap_content = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap_content += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    today = datetime.date.today().isoformat()
    
    for url in generated_urls:
        sitemap_content += '  <url>\n'
        sitemap_content += f'    <loc>{base_url}{url}</loc>\n'
        sitemap_content += f'    <lastmod>{today}</lastmod>\n'
        sitemap_content += '    <priority>0.8</priority>\n'
        sitemap_content += '  </url>\n'
    
    sitemap_content += '</urlset>'
    
    with open(os.path.join(output_dir, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(sitemap_content)
        
    # ROBOTS.TXT OLUŞTUR
    robots_content = "User-agent: *\n"
    robots_content += "Allow: /\n"
    robots_content += f"Sitemap: {base_url}sitemap.xml"
    
    with open(os.path.join(output_dir, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(robots_content)

    print(f"\n✅ BAŞARILI! SEO dosyaları (sitemap.xml, robots.txt) üretildi.")

if __name__ == "__main__":
    build_site()