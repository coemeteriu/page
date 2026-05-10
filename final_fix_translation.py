import re
import os

# Paths
TRANSLATION_FILE = r"C:\PAPTBR-Pokemon-Anil-PT-BR - Copia\Data\messages_hashes\messages_hashes.txt"
PBS_ITEMS = r"C:\PAPTBR-Pokemon-Anil-PT-BR\PBS\items.txt"
ITENS_MD = r"e:\last deploy site\wiki\itens.md"

def normalize(text):
    if not text: return ""
    return " ".join(text.split()).strip()

def load_data():
    translations = {}
    print("Loading translations...")
    with open(TRANSLATION_FILE, "r", encoding="latin-1", errors="replace") as f:
        for line in f:
            if "|||" in line:
                parts = line.split("|||")
                if len(parts) >= 3:
                    spa = normalize(parts[1])
                    por = normalize(re.sub(r"(\d+|FUGITIVO|SUB|0_\d+)$", "", parts[2]))
                    if spa and por:
                        if spa not in translations or len(por) > len(translations[spa]):
                            translations[spa] = por
    
    item_db = {}
    print("Loading PBS...")
    with open(PBS_ITEMS, "r", encoding="latin-1", errors="replace") as f:
        current_id = None
        for line in f:
            line = line.strip()
            if line.startswith("[") and line.endswith("]"):
                current_id = line[1:-1].upper()
                item_db[current_id] = {"name": "", "desc": ""}
            elif current_id:
                if line.startswith("Name = "):
                    item_db[current_id]["name"] = normalize(line[7:])
                elif line.startswith("Description = "):
                    item_db[current_id]["desc"] = normalize(line[14:])
    return translations, item_db

def apply_translation():
    trans, db = load_data()
    with open(ITENS_MD, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    for line in lines:
        if "|" in line and "![" in line:
            id_match = re.search(r"!\[(.*?)\]", line)
            if id_match:
                internal_id = id_match.group(1).upper()
                if internal_id in db:
                    spa_name = db[internal_id]["name"]
                    spa_desc = db[internal_id]["desc"]
                    
                    # Translate Name
                    if spa_name in trans:
                        line = re.sub(r"\*\*(.*?)\*\*", f"**{trans[spa_name]}**", line, 1)
                    
                    # Translate Description
                    if spa_desc in trans:
                        parts = line.split("|")
                        if len(parts) >= 5:
                            parts[4] = f" {trans[spa_desc]} "
                            line = "|".join(parts)
                            
                    # Restore MT/MO
                    if internal_id.startswith("TM") or internal_id.startswith("HM"):
                        num = re.search(r"(\d+)", internal_id)
                        if num:
                            prefix = "MT" if internal_id.startswith("TM") else "MO"
                            line = re.sub(r"\*\*(.*?)\*\*", f"**{prefix}{num.group(1)}**", line, 1)

        new_lines.append(line)
        
    with open(ITENS_MD, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
    print("Translation applied successfully to itens.md")

if __name__ == "__main__":
    apply_translation()
