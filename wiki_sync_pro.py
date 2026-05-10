import re
import os

# Paths
TRANSLATION_FILE = r"C:\PAPTBR-Pokemon-Anil-PT-BR - Copia\Data\messages_hashes\messages_hashes.txt"
PBS_ITEMS = r"C:\PAPTBR-Pokemon-Anil-PT-BR\PBS\items.txt"
WIKI_DIR = r"e:\last deploy site\wiki"
SPRITES_DIR = r"e:\last deploy site\wiki\sprites"

def normalize(text):
    return " ".join(text.split()).strip()

def load_master_data():
    translations = {}
    print("Loading master translation map...")
    try:
        # Standard encoding for these game files is often latin-1 or windows-1252
        with open(TRANSLATION_FILE, "r", encoding="latin-1") as f:
            content = f.read()
                
        pattern = re.compile(r"\|\|\|(.*?)\|\|\|(.*?)(?=\d+\|\|\||$)")
        matches = pattern.findall(content)
        for spa, por in matches:
            spa_norm = normalize(spa)
            por_clean = re.sub(r"(\d+|FUGITIVO|SUB|0_\d+)$", "", por).strip()
            if spa_norm and por_clean:
                if spa_norm not in translations or len(por_clean) > len(translations[spa_norm]):
                    translations[spa_norm] = por_clean
    except Exception as e:
        print(f"Error loading translations: {e}")
    
    item_db = {}
    print("Parsing PBS items...")
    try:
        with open(PBS_ITEMS, "r", encoding="latin-1", errors="replace") as f:
            current_id = None
            for line in f:
                line = line.strip()
                if line.startswith("[") and line.endswith("]"):
                    current_id = line[1:-1]
                    item_db[current_id] = {"desc": "", "name": ""}
                elif current_id:
                    if line.startswith("Name = "):
                        item_db[current_id]["name"] = normalize(line[7:])
                    elif line.startswith("Description = "):
                        item_db[current_id]["desc"] = normalize(line[14:])
    except Exception as e:
        print(f"Error parsing PBS: {e}")

    return translations, item_db

def get_available_sprites():
    if not os.path.exists(SPRITES_DIR):
        return {}
    return {f.lower(): f for f in os.listdir(SPRITES_DIR)}

def sync_wiki():
    translations, item_db = load_master_data()
    sprites = get_available_sprites()
    
    sorted_spa = sorted(translations.keys(), key=len, reverse=True)
    
    for root, dirs, files in os.walk(WIKI_DIR):
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)
                print(f"Processing {file}...")
                
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                
                updated_lines = []
                for line in lines:
                    # 1. Handle Item Table Rows
                    if "|" in line and "![" in line:
                        id_match = re.search(r"!\[(.*?)\]", line)
                        if id_match:
                            internal_id = id_match.group(1).upper()
                            
                            if internal_id in item_db:
                                spa_name = item_db[internal_id]["name"]
                                spa_desc = item_db[internal_id]["desc"]
                                
                                if spa_name in translations:
                                    line = re.sub(r"\*\*(.*?)\*\*", f"**{translations[spa_name]}**", line, 1)
                                
                                if spa_desc in translations:
                                    parts = line.split("|")
                                    if len(parts) >= 5:
                                        parts[4] = f" {translations[spa_desc]} "
                                        line = "|".join(parts)
                                        
                                if internal_id.startswith("TM") or internal_id.startswith("HM"):
                                    num_match = re.search(r"(\d+)", internal_id)
                                    if num_match:
                                        n = num_match.group(1)
                                        prefix = "MT" if internal_id.startswith("TM") else "MO"
                                        # Fix Name Column for TMs
                                        line = re.sub(r"\*\*(.*?)\*\*", f"**{prefix}{n}**", line, 1)

                        # Fix Sprite Links
                        def fix_sprite(match):
                            alt = match.group(1)
                            path = match.group(2)
                            filename = path.split('/')[-1]
                            if "." not in filename: filename += ".png"
                            
                            name_lower = filename.lower()
                            if name_lower in sprites:
                                return f"![{alt}](sprites/{sprites[name_lower]})"
                            
                            # Try to match based on the ALT text if path is generic
                            alt_lower = alt.lower() + ".png"
                            if alt_lower in sprites:
                                return f"![{alt}](sprites/{sprites[alt_lower]})"
                                
                            if "tm" in name_lower or "mt" in name_lower:
                                return f"![{alt}](sprites/machine_NORMAL.png)"
                            return match.group(0)

                        line = re.sub(r"!\[(.*?)\]\(sprites/(.*?)\)", fix_sprite, line)

                    # 2. Global Phrase Replacement (Long phrases only)
                    for spa in sorted_spa:
                        if len(spa) < 15: continue
                        if spa in normalize(line):
                            # Try to find a way to replace while preserving markdown
                            # We replace the closest matching substring
                            # This is fuzzy but effective for descriptions
                            parts = line.split("|")
                            for i, p in enumerate(parts):
                                if spa in normalize(p):
                                    # Identify the part of p that matches spa roughly
                                    # Since we normalized, we just replace the whole text content of the cell
                                    parts[i] = f" {translations[spa]} "
                            line = "|".join(parts)
                            
                    updated_lines.append(line)

                with open(file_path, "w", encoding="utf-8") as f:
                    f.writelines(updated_lines)

if __name__ == "__main__":
    print("Starting Wiki Sync Pro v3 (Final)...")
    sync_wiki()
    print("Done.")
