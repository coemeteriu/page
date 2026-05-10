import os

def final_polish():
    input_file = 'wiki/itens.md'
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    new_lines = []
    in_first_section = True
    
    for line in lines:
        if '## 💰 Itens de Compra e Venda' in line:
            in_first_section = False
        
        if in_first_section and '|' in line and '$0' in line:
            parts = line.split('|')
            if len(parts) >= 4:
                # Column index 3 is price (0, 1, 2, 3)
                if '$0' in parts[3]:
                    parts[3] = ' — '
                    line = '|'.join(parts)
        
        # Encoding fixes
        line = line.replace('Ã gua', 'Água')
        line = line.replace('Ã¡', 'á')
        line = line.replace('Ã£', 'ã')
        line = line.replace('Ã©', 'é')
        line = line.replace('Ã­', 'í')
        line = line.replace('Ã³', 'ó')
        line = line.replace('Ãº', 'ú')
        line = line.replace('Ã ', 'Á')
        line = line.replace('Ã¢', 'â')
        line = line.replace('Ã´', 'ô')
        
        new_lines.append(line)
        
    with open(input_file, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

if __name__ == "__main__":
    final_polish()
