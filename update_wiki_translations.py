import re
import os

# Paths
TRANSLATION_FILE = r"C:\PAPTBR-Pokemon-Anil-PT-BR - Copia\Data\messages_hashes\messages_hashes.txt"
WIKI_FILE = r"e:\last deploy site\wiki\itens.md"
OUTPUT_FILE = r"e:\last deploy site\wiki\itens.md"

def load_translations():
    translations = {}
    
    try:
        try:
            with open(TRANSLATION_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            with open(TRANSLATION_FILE, "r", encoding="windows-1252") as f:
                lines = f.readlines()
                
        for line in lines:
            line = line.strip()
            if not line: continue
            
            # Pattern for ID|||Spanish|||Portuguese
            parts = re.split(r"\|\|\|", line)
            
            if len(parts) >= 3:
                # The first part is the ID
                # The second part is SPA
                # The third part is POR (might have the next ID attached)
                spa = parts[1].strip()
                por = parts[2].strip()
                
                # Clean POR from trailing ID (digits or specific keywords)
                por_clean = re.sub(r"(\d+|FUGITIVO|SUB|0_\d+)$", "", por).strip()
                if spa and por_clean:
                    translations[spa] = por_clean
                
                # Handle concatenated entries: ID1|||SPA1|||POR1ID2|||SPA2|||POR2...
                # parts[3] would be SPA2, parts[4] would be POR2
                for i in range(3, len(parts), 2):
                    if i + 1 < len(parts):
                        spa_next = parts[i].strip()
                        por_next = parts[i+1].strip()
                        por_next_clean = re.sub(r"(\d+|FUGITIVO|SUB|0_\d+)$", "", por_next).strip()
                        if spa_next and por_next_clean:
                            translations[spa_next] = por_next_clean

    except Exception as e:
        print(f"Error reading translation file: {e}")
    
    return translations

def update_wiki(translations):
    if not translations:
        print("No translations loaded. Aborting.")
        return

    updated_lines = []
    name_count = 0
    desc_count = 0
    
    try:
        with open(WIKI_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in lines:
            if line.startswith("|") and "![" in line:
                parts = line.split("|")
                if len(parts) >= 5:
                    # parts[2] is Item Name: **Name**
                    name_match = re.search(r"\*\*(.*?)\*\*", parts[2])
                    if name_match:
                        spa_name = name_match.group(1).strip()
                        if spa_name in translations:
                            parts[2] = parts[2].replace(spa_name, translations[spa_name])
                            name_count += 1
                    
                    # parts[4] is Description
                    spa_desc = parts[4].strip()
                    if spa_desc in translations:
                        parts[4] = f" {translations[spa_desc]} "
                        desc_count += 1
                    
                    line = "|".join(parts)
            
            updated_lines.append(line)

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)
            print(f"Successfully updated {WIKI_FILE}.")
            print(f"Replaced {name_count} names and {desc_count} descriptions.")

    except Exception as e:
        print(f"Error updating wiki file: {e}")

if __name__ == "__main__":
    print("Loading translations...")
    trans_map = load_translations()
    print(f"Loaded {len(trans_map)} unique translation pairs.")
    
    # Debug common items
    test_items = ["Poción", "Repelente", "Antídoto", "Superpoción"]
    for item in test_items:
        if item in trans_map:
            print(f"Mapping found: {item} -> {trans_map[item]}")
        else:
            print(f"Warning: No mapping found for '{item}'")

    print("Updating Wiki...")
    update_wiki(trans_map)
