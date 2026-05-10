import os

def fix_download_links():
    target_exts = ('.html',)
    skip_folders = ('backup', 'backup_antigravity')
    
    for root, dirs, files in os.walk('.'):
        if any(skip in root for skip in skip_folders):
            continue
            
        for file in files:
            if file.endswith(target_exts):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    if 'download.html' in content:
                        new_content = content.replace('download.html', 'download/index.html')
                        with open(path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        print(f"Corrigido: {path}")
                except Exception as e:
                    print(f"Erro em {path}: {e}")

if __name__ == "__main__":
    fix_download_links()
