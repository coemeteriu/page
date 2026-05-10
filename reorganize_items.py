import re

WIKI_FILE = r"e:\last deploy site\wiki\itens.md"

def reorganize_items():
    try:
        with open(WIKI_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        header = []
        priced_items = []
        zero_items = []
        
        for line in lines:
            if line.startswith("#") or line.strip() == "" or "Preço" in line or "---" in line:
                if not priced_items and not zero_items:
                    header.append(line)
                continue
            
            if line.startswith("|") and "![" in line:
                # Extract price
                parts = line.split("|")
                if len(parts) >= 4:
                    price_str = parts[3].strip().replace("$", "")
                    try:
                        price = int(price_str)
                    except:
                        price = 0
                    
                    # Correction: Pico -> Machado (or similar)
                    if "**Pico**" in line:
                        line = line.replace("**Pico**", "**Machado de Quebra**")
                    if "**Talador**" in line:
                        line = line.replace("**Talador**", "**Machado de Corte**")
                        
                    if price > 0:
                        priced_items.append(line)
                    else:
                        zero_items.append(line)
        
        # Build the new content
        new_content = [
            "# Catálogo de Itens - Pokémon Añil\n\n",
            "Esta lista contém todos os itens disponíveis no jogo, divididos entre itens comerciais e ferramentas de utilidade.\n\n",
            "## 🛠️ Ferramentas e Itens Especiais\n",
            "Estes itens não podem ser comprados ou vendidos e são obtidos através da história ou eventos.\n\n",
            "| Sprite | Item | Preço | Descrição |\n",
            "| :---: | :--- | :--- | :--- |\n"
        ]
        new_content.extend(zero_items)
        
        new_content.append("\n## 💰 Itens de Compra e Venda\n")
        new_content.append("Itens comuns que podem ser adquiridos em lojas ou encontrados pelo mapa.\n\n")
        new_content.append("| Sprite | Item | Preço | Descrição |\n")
        new_content.append("| :---: | :--- | :--- | :--- |\n")
        new_content.extend(priced_items)
        
        with open(WIKI_FILE, "w", encoding="utf-8") as f:
            f.writelines(new_content)
            print("Successfully reorganized itens.md")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    reorganize_items()
