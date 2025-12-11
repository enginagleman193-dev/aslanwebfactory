import os
import subprocess

def push_site(repo_url, output_folder, commit_message="Site guncellendi"):
    print(f"--- GITHUB OPERASYONU BAŞLIYOR ---")
    
    # 1. Output klasörüne git
    os.chdir(output_folder)
    
    try:
        # Git var mı kontrol et, yoksa başlat
        if not os.path.exists(".git"):
            subprocess.run(["git", "init"], check=True)
            print("> Git başlatıldı (Init).")
            # Ana dal ismini 'main' yap
            subprocess.run(["git", "branch", "-M", "main"], check=True)
        
        # 2. Remote (Hedef Depo) Ayarı
        # Önce mevcut remote'u sil (Eğer varsa, çakışma olmasın)
        subprocess.run(["git", "remote", "remove", "origin"], stderr=subprocess.DEVNULL)
        
        # Yeni adresi ekle
        subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
        print(f"> Hedef depo eklendi: {repo_url}")
        
        # 3. Dosyaları Ekle ve Paketle
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", commit_message], stderr=subprocess.DEVNULL)
        print("> Dosyalar paketlendi (Commit).")
        
        # 4. Fırlat! (Force Push kullanıyoruz ki çakışma olmasın)
        print("> GitHub'a yükleniyor... (Bu işlem internet hızına göre sürer)")
        subprocess.run(["git", "push", "-u", "origin", "main", "--force"], check=True)
        
        print("✅ BAŞARILI! Site GitHub'da yayında.")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ HATA: Git işlemi başarısız oldu.\nDetay: {e}")
        return False
    except Exception as e:
        print(f"❌ BEKLENMEYEN HATA: {e}")
        return False