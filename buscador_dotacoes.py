import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import sys
import webbrowser
import tempfile
from datetime import datetime
from difflib import SequenceMatcher
import subprocess
import threading
from PIL import Image, ImageTk


def get_base_path():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def find_csv():
    base = get_base_path()
    csvs = [f for f in os.listdir(base) if f.lower().endswith(".csv")]
    if not csvs:
        return None
    if len(csvs) == 1:
        return os.path.join(base, csvs[0])
    preferred = [f for f in csvs if "despesa" in f.lower() or "dotacao" in f.lower()]
    if preferred:
        return os.path.join(base, preferred[0])
    return os.path.join(base, csvs[0])


CSV_PATH = find_csv()

NATUREZAS = [
    "Todas",
    "3.1.90.11 - Vencimentos e Vantagens Fixas",
    "3.1.90.13 - Contribuições Patronais",
    "3.3.90.14 - Diárias - Civil",
    "3.3.90.30 - Material de Consumo",
    "3.3.90.32 - Material p/ Distribuição Gratuita",
    "3.3.90.36 - Outros Serviços de Terceiros - PF",
    "3.3.90.39 - Outros Serviços de Terceiros - PJ",
    "3.3.90.48 - Outros Auxílios Financeiros a PF",
    "4.4.90.51 - Obras e Instalações",
    "4.4.90.52 - Equipamentos e Material Permanente",
]

RECURSOS = [
    "Todos",
    "Recursos Ordinários (Livres)",
    "Recursos do Tesouro",
    "Saúde - Receitas Vinculadas (EC 29/00 - 15%)",
    "Bloco de Custeio - Saúde",
    "Atenção Básica",
    "Educação - FUNDEB",
    "Salário Educação",
    "Royalties e Compensações Financeiras",
    "COSIP - Iluminação Pública",
    "CIDE",
    "Taxas - Poder de Polícia",
    "Taxas - Prestação de Serviços",
    "Receitas de Alienações de Ativos",
    "Transferências Voluntárias",
    "Assistência Social - SUAS",
    "FNAS PPAS III PAEF",
    "Emendas Parlamentares",
]

DEPARTAMENTOS = [
    "Todos",
    "GABINETE DO PREFEITO",
    "ASSESSORIA JURIDICA",
    "ADMINISTRAÇÃO",
    "DIVISÃO DE RECURSOS HUMANOS",
    "DIVISÃO DE PATRIMONIO",
    "DIVISÃO DE PLANEJAMENTO",
    "ADMINISTRAÇÃO FAZENDARIA",
    "DIVISÃO DE CONTABILIDADE",
    "DIVISÃO DE TRIBUTAÇÃO",
    "DIVISÃO DE TESOURARIA",
    "DIVISÃO DE LICITAÇÃO E COMPRAS",
    "DIVISÃO DE COMPRAS E ALMOXARIFADO",
    "ADMIN. DO DEPTO DE OBRAS",
    "DIVISÃO DE SERVIÇOS PUBLICOS",
    "DIVISÃO DE GESTÃO",
    "DIVISÃO DE DIREÇÃO HOSPITALAR",
    "DIVISÃO DE VIGILANCIA SANITÁRIA",
    "ADMINISTRAÇÃO DO DEPARTAMENTO DE EDUCAÇÃO",
    "DIVISÃO DE TRANSPORTE ESCOLAR",
    "DIVISÃO DE CULTURA",
    "ADMINISTRAÇÃO DA AGRICULTURA",
    "DIVISÃO DE ESPORTES",
    "DEPARTAMENTO DE TURISMO E MEIO AMBIENTE",
    "ADMINISTRAÇÃO DO DEPARTAMENTO DE FROTAS",
    "DIVISÃO DE ASSISTENCIA FARMACÊUTICA",
    "CÂMARA DE VEREADORES",
    "PRVIDENCIA SOCIAL",
    "RESERVA DE CONTINGENCIA",
]

FUNCOES = [
    "Todas",
    "Legislativa",
    "Administração",
    "Segurança Pública",
    "Educação",
    "Saúde",
    "Gestão Orçamentária e Financeira",
    "Transporte",
    "Habitação e Urbanismo",
    "Agricultura",
    "Assistência Social",
    "Trabalho",
    "Cultura",
    "Desporto e Lazer",
    "Encargos Especiais",
]

RECURSO_MAP = {
    "Todos": "",
    "Recursos Ordinários (Livres)": "ORDINÁRIOS",
    "Recursos do Tesouro": "TESOURO",
    "Saúde - Receitas Vinculadas (EC 29/00 - 15%)": "EC 29/00",
    "Bloco de Custeio - Saúde": "BLOCO DE CUSTEIO",
    "Atenção Básica": "ATENÇÃO BÁSICA",
    "Educação - FUNDEB": "FUNDEB",
    "Salário Educação": "SALÁRIO EDUCAÇÃO",
    "Royalties e Compensações Financeiras": "ROYALTIES",
    "COSIP - Iluminação Pública": "COSIP",
    "CIDE": "CIDE",
    "Taxas - Poder de Polícia": "PODER DE POLÍCIA",
    "Taxas - Prestação de Serviços": "PRESTAÇÃO DE SERVIÇOS",
    "Receitas de Alienações de Ativos": "ALIENAÇÕES",
    "Transferências Voluntárias": "TRANSFERÊNCIAS VOLUNTÁRIAS",
    "Assistência Social - SUAS": "SUAS",
    "FNAS PPAS III PAEF": "PAEF",
    "Emendas Parlamentares": "EMENDA",
}

NATUREZA_MAP = {
    "Todas": "",
    "3.1.90.11 - Vencimentos e Vantagens Fixas": "3.1.90.11",
    "3.1.90.13 - Contribuições Patronais": "3.1.90.13",
    "3.3.90.14 - Diárias - Civil": "3.3.90.14",
    "3.3.90.30 - Material de Consumo": "3.3.90.30",
    "3.3.90.32 - Material p/ Distribuição Gratuita": "3.3.90.32",
    "3.3.90.36 - Outros Serviços de Terceiros - PF": "3.3.90.36",
    "3.3.90.39 - Outros Serviços de Terceiros - PJ": "3.3.90.39",
    "3.3.90.48 - Outros Auxílios Financeiros a PF": "3.3.90.48",
    "4.4.90.51 - Obras e Instalações": "4.4.90.51",
    "4.4.90.52 - Equipamentos e Material Permanente": "4.4.90.52",
}

COLUNAS_DETALHES = [
    ("Entidade", "Entidade"),
    ("Nº Organograma", "Número do Organograma"),
    ("Departamento", "Descrição do organograma"),
    ("Nº da Ação", "Número da ação"),
    ("Descrição da Ação", "Descrição da ação"),
    ("Nº do Programa", "Número do programa"),
    ("Descrição do Programa", "Descrição do programa"),
    ("Função", "Número da função"),
    ("Descrição da Função", "Descrição da função"),
    ("Subfunção", "Número da subfunção"),
    ("Descrição da Subfunção", "Descrição da subfunção"),
    ("ID da Despesa", "Número da despesa"),
    ("Natureza de Despesa", "Natureza de Despesa"),
    ("Descrição da Natureza", "Descrição da natureza de despesa"),
    ("Código do Recurso", "Recurso"),
    ("Descrição do Recurso", "Descrição do recurso"),
    ("Saldo Atual", "Saldo atual da despesa"),
]

dados_cache = []
resultados_cache = []


def get_mem_usage():
    try:
        pid = os.getpid()
        output = subprocess.check_output(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV'], shell=True).decode('utf-8', errors='ignore')
        lines = output.strip().split('\n')
        if len(lines) > 1:
            reader = csv.reader([lines[-1]])
            row = next(reader)
            mem_str = row[4].replace(' K', '').replace(',', '')
            return float(mem_str) / 1024
    except Exception:
        return 0
    return 0


def load_csv():
    global dados_cache
    if dados_cache:
        return dados_cache
    if not os.path.exists(CSV_PATH):
        messagebox.showerror("Erro", f"Arquivo não encontrado:\n{CSV_PATH}")
        return []
    try:
        with open(CSV_PATH, encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter=";")
            dados_cache = list(reader)
        return dados_cache
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao ler CSV:\n{e}")
        return []


def parse_valor(valor_str):
    try:
        return float(valor_str.replace(".", "").replace(",", "."))
    except (ValueError, AttributeError):
        return 0.0


def format_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def buscar():
    global resultados_cache
    dados = load_csv()
    if not dados:
        return

    depto = combo_depto.get()
    funcao = combo_funcao.get()
    natureza_key = combo_natureza.get()
    recurso_key = combo_recurso.get()
    natureza_code = NATUREZA_MAP.get(natureza_key, "")
    recurso_text = RECURSO_MAP.get(recurso_key, "")
    try:
        saldo_min = float(entry_saldo.get().replace(",", "."))
    except ValueError:
        saldo_min = 0.0
    termo = entry_termo.get().strip().upper()

    lbl_status.config(text="⏳ Buscando...", foreground="#e67e22")
    root.update()

    def worker():
        global resultados_cache
        res = []
        for row in dados:
            depto_val = row.get("Descrição do organograma", "")
            funcao_val = row.get("Descrição da função", "")
            natureza_val = row.get("Natureza de Despesa", "")
            desc_natureza = row.get("Descrição da natureza de despesa", "")
            recurso_val = row.get("Descrição do recurso", "")
            saldo_val = row.get("Saldo atual da despesa", "0")
            acao = row.get("Descrição da ação", "")

            if depto != "Todos" and depto not in depto_val: continue
            if funcao != "Todas" and funcao not in funcao_val: continue
            if natureza_code and not natureza_val.startswith(natureza_code): continue
            if recurso_text and recurso_text not in recurso_val: continue
            if parse_valor(saldo_val) < saldo_min: continue
            if termo:
                texto_busca = f"{acao} {depto_val} {desc_natureza}".upper()
                if termo not in texto_busca: continue
            res.append(row)
        resultados_cache = res
        root.after(0, update_ui_busca)

    def update_ui_busca():
        for item in tree.get_children(): tree.delete(item)
        for row in resultados_cache:
            tree.insert("", tk.END, values=(
                row.get("Número da despesa", ""),
                row.get("Descrição do organograma", ""),
                row.get("Descrição da ação", ""),
                row.get("Natureza de Despesa", "")[:10],
                row.get("Descrição da natureza de despesa", ""),
                row.get("Descrição do recurso", ""),
                format_moeda(parse_valor(row.get("Saldo atual da despesa", "0"))),
            ))
        lbl_contador.config(text=f"Encontrados: {len(resultados_cache)} dotação(ões)")
        atualizar_saldo_total()
        lbl_mem.config(text=f"RAM: {get_mem_usage():.1f} MB")
        lbl_status.config(text="✅ Pronto", foreground="#27ae60")

    threading.Thread(target=worker, daemon=True).start()


def atualizar_saldo_total():
    total = sum(parse_valor(r.get("Saldo atual da despesa", "0")) for r in resultados_cache)
    lbl_saldo_total.config(text=f"Saldo total: {format_moeda(total)}")


def limpar():
    global resultados_cache
    combo_depto.current(0)
    combo_funcao.current(0)
    combo_natureza.current(0)
    combo_recurso.current(0)
    entry_saldo.delete(0, tk.END)
    entry_termo.delete(0, tk.END)
    for item in tree.get_children():
        tree.delete(item)
    resultados_cache = []
    lbl_contador.config(text="Encontrados: 0 dotação(ões)")
    lbl_saldo_total.config(text="Saldo total: R$ 0,00")


def buscar_semelhantes():
    global resultados_cache
    selected = tree.selection()
    if not selected:
        messagebox.showinfo("Info", "Selecione uma dotação para buscar semelhantes.")
        return

    idx = tree.index(selected[0])
    if idx >= len(resultados_cache): return

    ref = resultados_cache[idx]
    ref_id = ref.get("Número da despesa", "")
    ref_natureza = ref.get("Natureza de Despesa", "")
    ref_depto = ref.get("Descrição do organograma", "")
    ref_recurso = ref.get("Descrição do recurso", "")
    ref_acao = ref.get("Descrição da ação", "")

    lbl_status.config(text="⏳ Buscando semelhantes...", foreground="#e67e22")
    root.update()

    def worker():
        global resultados_cache
        sem = []
        for row in dados_cache:
            if row.get("Número da despesa", "") == ref_id: continue
            pontos = 0
            if ref_natureza and row.get("Natureza de Despesa", "").startswith(ref_natureza[:10]): pontos += 3
            if ref_recurso and row.get("Descrição do recurso", "") == ref_recurso: pontos += 3
            if ref_acao:
                row_acao = row.get("Descrição da ação", "")
                if row_acao and SequenceMatcher(None, ref_acao.lower(), row_acao.lower()).ratio() > 0.7: pontos += 2
            if ref_depto and row.get("Descrição do organograma", "") == ref_depto: pontos += 1
            if pontos >= 3: sem.append((pontos, row))
        sem.sort(key=lambda x: x[0], reverse=True)
        resultados_cache = [s[1] for s in sem]
        root.after(0, lambda: update_ui_semelhantes(sem, ref_id))

    def update_ui_semelhantes(sem, ref_id):
        for item in tree.get_children(): tree.delete(item)
        for pontos, row in sem:
            tree.insert("", tk.END, values=(
                row.get("Número da despesa", ""),
                row.get("Descrição do organograma", ""),
                row.get("Descrição da ação", ""),
                row.get("Natureza de Despesa", "")[:10],
                row.get("Descrição da natureza de despesa", ""),
                row.get("Descrição do recurso", ""),
                format_moeda(parse_valor(row.get("Saldo atual da despesa", "0"))),
            ))
        max_pontos = sem[0][0] if sem else 0
        lbl_contador.config(text=f"Semelhantes a ID {ref_id}: {len(sem)} | Melhor: {max_pontos} pts")
        atualizar_saldo_total()
        lbl_mem.config(text=f"RAM: {get_mem_usage():.1f} MB")
        lbl_status.config(text="✅ Pronto", foreground="#27ae60")

    threading.Thread(target=worker, daemon=True).start()


def copiar_id():
    selected = tree.selection()
    if not selected:
        messagebox.showinfo("Info", "Selecione uma dotação na tabela.")
        return
    item = tree.item(selected[0])
    id_despesa = item["values"][0]
    root.clipboard_clear()
    root.clipboard_append(str(id_despesa))
    messagebox.showinfo("Copiado", f"ID da despesa copiado: {id_despesa}")


def mostrar_detalhes(event=None):
    selected = tree.selection()
    if not selected:
        return

    idx = tree.index(selected[0])
    if idx >= len(resultados_cache):
        return

    row = resultados_cache[idx]

    win = tk.Toplevel(root)
    win.title(f"Detalhes da Dotação - ID {row.get('Número da despesa', '')}")
    win.geometry("600x620")
    win.minsize(500, 400)
    win.configure(bg="#f0f0f0")
    win.transient(root)
    win.grab_set()

    frame_header = tk.Frame(win, bg="#1a3c6e", height=45)
    frame_header.pack(fill=tk.X)
    tk.Label(frame_header, text="DETALHES DA DOTAÇÃO", font=("Segoe UI", 13, "bold"), bg="#1a3c6e", fg="white").pack(pady=10)

    canvas = tk.Canvas(win, bg="#f0f0f0", highlightthickness=0)
    scrollbar_det = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#f0f0f0")

    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar_det.set)

    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
    scrollbar_det.pack(side=tk.RIGHT, fill=tk.Y)

    for i, (label, key) in enumerate(COLUNAS_DETALHES):
        bg = "#ffffff" if i % 2 == 0 else "#e8f0f8"
        f = tk.Frame(scrollable_frame, bg=bg, highlightbackground="#d0d0d0", highlightthickness=1)
        f.pack(fill=tk.X, pady=1, padx=5)

        tk.Label(f, text=label, font=("Segoe UI", 8, "bold"), bg=bg, fg="#555", anchor="w", width=20).pack(side=tk.LEFT, padx=6, pady=4)
        tk.Label(f, text=str(row.get(key, "")), font=("Segoe UI", 9), bg=bg, fg="#1a3c6e", anchor="w", wraplength=380).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=4)

    frame_footer = tk.Frame(win, bg="#f0f0f0")
    frame_footer.pack(fill=tk.X, padx=10, pady=8)

    btn_copiar_det = ttk.Button(frame_footer, text="Copiar ID", command=lambda: _copiar_id_detalhe(row.get("Número da despesa", ""), win))
    btn_copiar_det.pack(side=tk.LEFT, padx=5)

    btn_imprimir = ttk.Button(frame_footer, text="Imprimir", command=lambda: _imprimir_detalhe(row))
    btn_imprimir.pack(side=tk.LEFT, padx=5)

    btn_fechar = ttk.Button(frame_footer, text="Fechar", command=win.destroy)
    btn_fechar.pack(side=tk.RIGHT, padx=5)


def _copiar_id_detalhe(id_val, win):
    root.clipboard_clear()
    root.clipboard_append(str(id_val))
    messagebox.showinfo("Copiado", f"ID copiado: {id_val}")


def _imprimir_detalhe(row):
    id_despesa = row.get("Número da despesa", "")
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Dotação ID {id_despesa}</title>
<style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; color: #333; }}
.header {{ background: #1a3c6e; color: white; padding: 15px 20px; border-radius: 6px; margin-bottom: 25px; }}
.header h1 {{ margin: 0; font-size: 20px; }}
.header p {{ margin: 5px 0 0; font-size: 13px; opacity: 0.85; }}
table {{ width: 100%; border-collapse: collapse; }}
th {{ text-align: left; background: #e8f0f8; padding: 10px 12px; font-size: 12px; color: #555; width: 200px; border-bottom: 1px solid #d0d0d0; }}
td {{ padding: 10px 12px; font-size: 13px; color: #1a3c6e; border-bottom: 1px solid #e8e8e8; }}
tr:nth-child(even) {{ background: #f9fafb; }}
.saldo {{ font-size: 16px; font-weight: bold; color: #1a3c6e; }}
.footer {{ margin-top: 30px; font-size: 11px; color: #999; text-align: center; }}
@media print {{
    body {{ margin: 20px; }}
    .header {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    th {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
    tr:nth-child(even) {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
}}
</style>
</head>
<body>
<div class="header">
    <h1>PREFEITURA MUNICIPAL DE INAJÁ</h1>
    <p>Detalhes da Dotação Orçamentária - ID {id_despesa}</p>
    <p>Emitido em: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
</div>
<table>"""

    for label, key in COLUNAS_DETALHES:
        val = str(row.get(key, ""))
        if key == "Saldo atual da despesa":
            val = f'<span class="saldo">{format_moeda(parse_valor(val))}</span>'
        html += f"<tr><th>{label}</th><td>{val}</td></tr>"

    html += """</table>
<div class="footer">Buscador de Dotações - Prefeitura Municipal de Inajá</div>
<script>window.onload = function() { window.print(); }</script>
</body>
</html>"""

    try:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8")
        tmp.write(html)
        tmp.close()
        webbrowser.open(tmp.name)
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao gerar relatório:\n{e}")


def exportar_csv():
    if not resultados_cache:
        messagebox.showinfo("Info", "Nenhum resultado para exportar. Faça uma busca primeiro.")
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        initialfile=f"dotacoes_export_{len(resultados_cache)}.csv",
        title="Exportar Resultados"
    )
    if not path:
        return

    try:
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["ID", "Departamento", "Ação", "Natureza", "Descrição da Natureza", "Recurso", "Saldo"])
            for row in resultados_cache:
                writer.writerow([
                    row.get("Número da despesa", ""),
                    row.get("Descrição do organograma", ""),
                    row.get("Descrição da ação", ""),
                    row.get("Natureza de Despesa", ""),
                    row.get("Descrição da natureza de despesa", ""),
                    row.get("Descrição do recurso", ""),
                    row.get("Saldo atual da despesa", ""),
                ])
        messagebox.showinfo("Sucesso", f"Exportado {len(resultados_cache)} dotações para:\n{path}")
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao exportar:\n{e}")


root = tk.Tk()
root.title("Buscador de Dotações - Prefeitura de Inajá")
root.geometry("1100x700")
root.minsize(800, 500)
root.configure(bg="#f0f0f0")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=25, font=("Segoe UI", 9))
style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
style.configure("TButton", font=("Segoe UI", 9))
style.configure("TLabel", font=("Segoe UI", 9), background="#f0f0f0")
style.configure("TCombobox", font=("Segoe UI", 9))

frame_top = tk.Frame(root, bg="#1a3c6e", height=50)
frame_top.pack(fill=tk.X)

brasao_path = os.path.join(get_base_path(), 'ina-1.png')
if os.path.exists(brasao_path):
    img_raw = Image.open(brasao_path)
    img_raw = img_raw.resize((45, 45), Image.Resampling.LANCZOS)
    brasao_photo = ImageTk.PhotoImage(img_raw)
    lbl_brasao = tk.Label(frame_top, image=brasao_photo, bg="#1a3c6e")
    lbl_brasao.image = brasao_photo
    lbl_brasao.pack(side=tk.LEFT, padx=15, pady=2)

lbl_title = tk.Label(frame_top, text="BUSCADOR DE DOTAÇÕES ORÇAMENTÁRIAS", font=("Segoe UI", 14, "bold"), bg="#1a3c6e", fg="white")
lbl_title.pack(pady=10)

frame_filtro = ttk.LabelFrame(root, text="Filtros", padding=10)
frame_filtro.pack(fill=tk.X, padx=10, pady=5)

row_inputs = tk.Frame(frame_filtro, bg="#f0f0f0")
row_inputs.pack(fill=tk.X, pady=2)

tk.Label(row_inputs, text="Departamento:", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
combo_depto = ttk.Combobox(row_inputs, values=DEPARTAMENTOS, width=22, state="readonly")
combo_depto.current(0)
combo_depto.pack(side=tk.LEFT, padx=(0, 6))

tk.Label(row_inputs, text="Função:", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
combo_funcao = ttk.Combobox(row_inputs, values=FUNCOES, width=18, state="readonly")
combo_funcao.current(0)
combo_funcao.pack(side=tk.LEFT, padx=(0, 6))

tk.Label(row_inputs, text="Natureza:", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
combo_natureza = ttk.Combobox(row_inputs, values=NATUREZAS, width=26, state="readonly")
combo_natureza.current(0)
combo_natureza.pack(side=tk.LEFT, padx=(0, 6))

tk.Label(row_inputs, text="Recurso:", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
combo_recurso = ttk.Combobox(row_inputs, values=RECURSOS, width=20, state="readonly")
combo_recurso.current(0)
combo_recurso.pack(side=tk.LEFT, padx=(0, 6))

row_inputs2 = tk.Frame(frame_filtro, bg="#f0f0f0")
row_inputs2.pack(fill=tk.X, pady=2)

tk.Label(row_inputs2, text="Saldo Mínimo (R$):", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
entry_saldo = ttk.Entry(row_inputs2, width=12)
entry_saldo.pack(side=tk.LEFT, padx=(0, 8))

tk.Label(row_inputs2, text="Buscar termo:", bg="#f0f0f0", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 3))
entry_termo = ttk.Entry(row_inputs2, width=28)
entry_termo.pack(side=tk.LEFT, padx=(0, 8))

frame_botoes = tk.Frame(frame_filtro, bg="#f0f0f0")
frame_botoes.pack(fill=tk.X, pady=(8, 2))

btn_buscar = ttk.Button(frame_botoes, text="Buscar", command=buscar)
btn_buscar.pack(side=tk.LEFT, padx=3)

btn_limpar = ttk.Button(frame_botoes, text="Limpar", command=limpar)
btn_limpar.pack(side=tk.LEFT, padx=3)

btn_copiar = ttk.Button(frame_botoes, text="Copiar ID", command=copiar_id)
btn_copiar.pack(side=tk.LEFT, padx=3)

btn_exportar = ttk.Button(frame_botoes, text="Exportar CSV", command=exportar_csv)
btn_exportar.pack(side=tk.LEFT, padx=3)

btn_semelhantes = ttk.Button(frame_botoes, text="Semelhantes", command=buscar_semelhantes)
btn_semelhantes.pack(side=tk.LEFT, padx=3)

frame_tabela = tk.Frame(root)
frame_tabela.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

cols = ("id", "departamento", "acao", "natureza", "descricao_natureza", "recurso", "saldo")
tree = ttk.Treeview(frame_tabela, columns=cols, show="headings", height=18)

tree.heading("id", text="ID")
tree.column("id", width=40, minwidth=40, anchor="center")
tree.heading("departamento", text="Departamento")
tree.column("departamento", width=160, minwidth=100)
tree.heading("acao", text="Ação")
tree.column("acao", width=220, minwidth=150)
tree.heading("natureza", text="Nat. Despesa")
tree.column("natureza", width=80, minwidth=60, anchor="center")
tree.heading("descricao_natureza", text="Descrição da Natureza")
tree.column("descricao_natureza", width=160, minwidth=100)
tree.heading("recurso", text="Recurso")
tree.column("recurso", width=180, minwidth=120)
tree.heading("saldo", text="Saldo Atual")
tree.column("saldo", width=110, minwidth=80, anchor="e")

scrollbar = ttk.Scrollbar(frame_tabela, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

tree.bind("<Double-1>", mostrar_detalhes)

frame_status = tk.Frame(root, bg="#f0f0f0")
frame_status.pack(fill=tk.X, padx=10, pady=5)

lbl_contador = ttk.Label(frame_status, text="Encontrados: 0 dotação(ões)")
lbl_contador.pack(side=tk.LEFT)

lbl_saldo_total = ttk.Label(frame_status, text="Saldo total: R$ 0,00", font=("Segoe UI", 9, "bold"), foreground="#1a3c6e")
lbl_saldo_total.pack(side=tk.LEFT, padx=20)

lbl_info = ttk.Label(frame_status, text="Duplo clique = detalhes  |  Busca por termo inclui: ação, departamento e natureza", foreground="gray")
lbl_info.pack(side=tk.RIGHT)

lbl_mem = ttk.Label(frame_status, text="RAM: 0.0 MB", font=("Segoe UI", 9, "bold"), foreground="#d9534f")
lbl_mem.pack(side=tk.RIGHT, padx=20)

lbl_status = ttk.Label(frame_status, text="✅ Pronto", font=("Segoe UI", 9, "bold"), foreground="#27ae60")
lbl_status.pack(side=tk.RIGHT, padx=20)

load_csv()
lbl_mem.config(text=f"RAM: {get_mem_usage():.1f} MB")

root.mainloop()
