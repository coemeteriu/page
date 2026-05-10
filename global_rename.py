import os

def global_rename():
    # Only target these extensions
    target_exts = ('.html', '.md')
    # Folders to skip
    skip_folders = ('backup', 'backup_antigravity', '.git', 'assets', 'images', 'sprites')
    
    count = 0
    for root, dirs, files in os.walk('.'):
        # Skip specific folders
        if any(skip in root for skip in skip_folders):
            continue
            
        for file in files:
            if file.endswith(target_exts):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    if 'Anil' in content or 'Añil' in content:
                        # Double replace to catch both versions
                        new_content = content.replace('Añil', 'Azul').replace('Anil', 'Azul')
                        
                        with open(path, 'w', encoding='utf-8') as f:
                            f.writelines(new_content)
                        print(f"Atualizado: {path}")
                        count += 1
                except Exception as e:
                    print(f"Erro ao processar {path}: {e}")
    
    print(f"Finalizado. {count} arquivos atualizados.")

if __name__ == "__main__":
    global_rename()
