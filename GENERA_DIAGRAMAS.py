import re
import os

def limpieza_mermaid_ai(texto):
    """Limpia el texto para que coincida con el formato que aceptó Mermaid.ai."""
    # Eliminamos caracteres que rompen la sintaxis: [], (), {}, ", '
    limpio = re.sub(r'[^A-Z0-9\s]', '', texto.upper())
    # Acortamos para que el nodo no sea gigante
    return " ".join(limpio.split())[:40]

def generar_mermaid(sql_raw):
    # 1. Limpieza de comentarios y normalización
    sql = re.sub(r'--.*', '', sql_raw)
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL).upper()
    
    lines = [l.strip() for l in sql.split('\n') if l.strip()]
    
    # Encabezado que funciona en Mermaid.ai
    mermaid = ["graph TD"]
    mermaid.append("    START(INICIO)")
    
    prev_node = "START"
    node_id = 0
    # Categorías para aplicar los estilos al final
    estilos = {"dec": [], "loop": [], "act": [], "exc": []}

    for line in lines:
        # Filtros de estructura para no ensuciar el diagrama
        if any(x in line for x in ["END IF", "END LOOP", "BEGIN", "AS", "CREATE", "REPLACE", "DECLARE", "END;"]):
            continue
            
        texto = limpieza_mermaid_ai(line.split(';')[0])
        if not texto: continue
        
        node_id += 1
        curr = f"NODE{node_id}"

        # Clasificación dinámica según el contenido de la línea SQL
        if "IF " in line:
            # Nodo de decisión: Rombo {}
            mermaid.append(f"    {prev_node} --> {curr}{{{texto}}}")
            estilos["dec"].append(curr)
        elif "WHILE" in line or "LOOP" in line:
            # Nodo de bucle: Usamos la sintaxis de texto entre comillas y paréntesis
            mermaid.append(f"    {prev_node} --> {curr}([\"{texto}\"])")
            estilos["loop"].append(curr)
        elif "EXCEPTION" in line or "WHEN " in line:
            # Nodo de excepción: Conexión discontinua -.-> y forma especial
            mermaid.append(f"    {prev_node} -.-> {curr}([\"{texto}\"])")
            estilos["exc"].append(curr)
        else:
            # Nodo de acción normal: Paréntesis simples (texto) para máxima compatibilidad
            mermaid.append(f"    {prev_node} --> {curr}({texto})")
            estilos["act"].append(curr)
        
        prev_node = curr

    mermaid.append(f"    {prev_node} --> END(FIN)")

    # Aplicación de los estilos exactos que pediste
    for n in estilos["dec"]: mermaid.append(f"    style {n} fill:#FF6347,color:#fff")
    for n in estilos["loop"]: mermaid.append(f"    style {n} fill:#4CAF50,color:#fff")
    for n in estilos["act"]: mermaid.append(f"    style {n} fill:#ADD8E6,color:#000")
    for n in estilos["exc"]: mermaid.append(f"    style {n} fill:#FFA07A,color:#fff")
    
    mermaid.append("    style START fill:#D1D100")
    mermaid.append("    style END fill:#D1D100")

    return "\n".join(mermaid)

def main():
    # Rutas dinámicas
    base = r"C:\Desarrollo Python\REINGENIERIA PROCESOS"
    sql_path = os.path.join(base, "procedimiento.sql")
    md_path = os.path.join(base, "diagrama_flujo.md")

    if not os.path.exists(sql_path):
        print(f"No se encontró el archivo: {sql_path}")
        return

    try:
        with open(sql_path, 'r', encoding='utf-8') as f:
            data = f.read()
        
        # Generación dinámica
        resultado = generar_mermaid(data)

        # Escritura limpia
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write("```mermaid\n" + resultado + "\n```")
        
        print("--- DIAGRAMA DINÁMICO GENERADO CON ÉXITO ---")
    except Exception as e:
        print(f"Error durante el proceso: {e}")

if __name__ == "__main__":
    main()