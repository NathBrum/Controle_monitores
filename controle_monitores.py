import pandas as pd
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# Arquivo CSV
ARQUIVO = "estoque_monitores.csv"

# Estoque inicial
estoque_inicial = pd.DataFrame({
    'Modelo': ['Dell', 'Lenovo'],
    'Quantidade': [53, 12],
    'CSP': ['Inicial', 'Inicial'],
    'Local': ['Estoque', 'Estoque'],
    'Data_Entrada_Estoque': [datetime.today().strftime("%d/%m/%Y"), datetime.today().strftime("%d/%m/%Y")],
    'Data_Instalacao_Sala': ['', ''],
    'Data_Retirada_Sala': ['', ''],
    'Dias_Na_Sala': ['', '']
})

# Carregar ou criar CSV
try:
    df = pd.read_csv(ARQUIVO)
except FileNotFoundError:
    df = estoque_inicial
    df.to_csv(ARQUIVO, index=False)

# Validar datas
def validar_data(data_str):
    try:
        return datetime.strptime(data_str, "%d/%m/%Y").date()
    except ValueError:
        return None

# Calcular dias na sala
def calcular_dias(row):
    try:
        if row['Data_Instalacao_Sala'] and row['Data_Retirada_Sala']:
            d1 = datetime.strptime(str(row['Data_Instalacao_Sala']), "%d/%m/%Y")
            d2 = datetime.strptime(str(row['Data_Retirada_Sala']), "%d/%m/%Y")
            return (d2 - d1).days
        else:
            return ''
    except:
        return ''

# Registrar movimentação
def registrar_movimentacao():
    global df
    tipo = tipo_var.get()
    modelo = modelo_var.get()
    csp = csp_var.get()
    local = local_var.get()
    
    try:
        quantidade = int(quantidade_var.get()) if quantidade_var.get() != '' else 0
    except ValueError:
        messagebox.showerror("Erro", "Quantidade deve ser um número inteiro")
        return
    
    data_instalacao = None
    data_retirada = None
    
    if tipo == "Instalar Sala":
        if data_instalacao_var.get() == '':
            messagebox.showerror("Erro", "Data de instalação na sala é obrigatória")
            return
        data_instalacao = validar_data(data_instalacao_var.get())
        if data_instalacao is None:
            messagebox.showerror("Erro", "Data inválida. Use DD/MM/YYYY")
            return

    elif tipo == "Retirar Sala":
        if data_retirada_var.get() == '':
            messagebox.showerror("Erro", "Data de retirada da sala é obrigatória")
            return
        data_retirada = validar_data(data_retirada_var.get())
        if data_retirada is None:
            messagebox.showerror("Erro", "Data inválida. Use DD/MM/YYYY")
            return

    elif tipo == "Saída Estoque":
        estoque_atual = df[df['Modelo']==modelo]['Quantidade'].sum()
        if quantidade > estoque_atual:
            messagebox.showerror("Erro", f"Estoque insuficiente para {modelo}. Atual: {estoque_atual}")
            return
        
        # Exigir datas de instalação
        if data_instalacao_var.get() == '':
            messagebox.showerror("Erro", "Data de instalação é obrigatória na saída do estoque")
            return
        data_instalacao = validar_data(data_instalacao_var.get())
        if data_instalacao is None:
            messagebox.showerror("Erro", "Data de instalação inválida. Use DD/MM/YYYY")
            return

        # Data de retirada pode ser vazia
        if data_retirada_var.get() != '':
            data_retirada = validar_data(data_retirada_var.get())
            if data_retirada is None:
                messagebox.showerror("Erro", "Data de retirada inválida. Use DD/MM/YYYY")
                return

    data_hoje = datetime.today().strftime("%d/%m/%Y")
    
    if tipo == "Entrada Estoque":
        nova_mov = {
            'Modelo': modelo,
            'Quantidade': quantidade,
            'CSP': csp,
            'Local': local,
            'Data_Entrada_Estoque': data_hoje,
            'Data_Instalacao_Sala': '',
            'Data_Retirada_Sala': '',
            'Dias_Na_Sala': ''
        }
    elif tipo == "Saída Estoque":
        nova_mov = {
            'Modelo': modelo,
            'Quantidade': -quantidade,
            'CSP': csp,
            'Local': local,
            'Data_Entrada_Estoque': '',
            'Data_Instalacao_Sala': data_instalacao.strftime("%d/%m/%Y"),
            'Data_Retirada_Sala': data_retirada.strftime("%d/%m/%Y") if data_retirada else '',
            'Dias_Na_Sala': ''
        }
    elif tipo == "Instalar Sala":
        nova_mov = {
            'Modelo': modelo,
            'Quantidade': 0,
            'CSP': csp,
            'Local': local,
            'Data_Entrada_Estoque': '',
            'Data_Instalacao_Sala': data_instalacao.strftime("%d/%m/%Y"),
            'Data_Retirada_Sala': '',
            'Dias_Na_Sala': ''
        }
    elif tipo == "Retirar Sala":
        nova_mov = {
            'Modelo': modelo,
            'Quantidade': quantidade,
            'CSP': csp,
            'Local': local,
            'Data_Entrada_Estoque': data_retirada.strftime("%d/%m/%Y"),
            'Data_Instalacao_Sala': '',
            'Data_Retirada_Sala': data_retirada.strftime("%d/%m/%Y"),
            'Dias_Na_Sala': ''
        }
    
    df = pd.concat([df, pd.DataFrame([nova_mov])], ignore_index=True)
    
    # Recalcular dias para todas as linhas
    df['Dias_Na_Sala'] = df.apply(calcular_dias, axis=1)
    
    df.to_csv(ARQUIVO, index=False)
    messagebox.showinfo("Sucesso", f"{tipo} registrada com sucesso!")
    atualizar_estoque()

# Atualiza tabelas
def atualizar_estoque():
    for i in tree.get_children():
        tree.delete(i)
    for i in tree_detalhe.get_children():
        tree_detalhe.delete(i)
    
    resumo = df.groupby('Modelo')['Quantidade'].sum().reset_index()
    for idx, row in resumo.iterrows():
        tree.insert('', 'end', values=(row['Modelo'], row['Quantidade']))
    
    for idx, row in df.iterrows():
        valores = (
            str(row['Modelo']),
            str(row['Quantidade']),
            str(row['CSP']),
            str(row['Local']),
            str(row['Data_Entrada_Estoque']),
            str(row['Data_Instalacao_Sala']),
            str(row['Data_Retirada_Sala']),
            str(row['Dias_Na_Sala'])
        )
        tree_detalhe.insert('', 'end', values=valores)

# Habilitar/desabilitar campos de datas
def atualizar_campos_datas(event=None):
    tipo = tipo_var.get()
    if tipo == "Instalar Sala":
        entry_instalacao.config(state="normal")
        entry_retirada.config(state="disabled")
    elif tipo == "Retirar Sala":
        entry_instalacao.config(state="disabled")
        entry_retirada.config(state="normal")
    elif tipo == "Saída Estoque":
        entry_instalacao.config(state="normal")
        entry_retirada.config(state="normal")
    else:  # Entrada Estoque
        entry_instalacao.config(state="disabled")
        entry_retirada.config(state="disabled")

# Janela principal
root = tk.Tk()
root.title("Controle de Monitores - Sala e Estoque")
root.geometry("1000x650")
root.minsize(900, 600)

# Estilo
style = ttk.Style()
style.configure("Treeview", rowheight=25, font=("Arial", 10))
style.configure("Treeview.Heading", font=("Arial", 11, "bold"))

# Frame Movimentação
frame = tk.Frame(root, pady=10)
frame.pack(padx=10, pady=10, fill='x')

labels = ["Tipo:", "Modelo:", "Quantidade:", "CSP:", "Local:", 
          "Data Instalação (DD/MM/YYYY):", "Data Retirada (DD/MM/YYYY):"]
tipo_var = tk.StringVar(value="Saída Estoque")
modelo_var = tk.StringVar(value="Dell")
quantidade_var = tk.StringVar()
csp_var = tk.StringVar()
local_var = tk.StringVar(value="Estoque")
data_instalacao_var = tk.StringVar()
data_retirada_var = tk.StringVar()

for i, text in enumerate(labels):
    tk.Label(frame, text=text, font=("Arial", 10, "bold")).grid(row=i, column=0, padx=5, pady=5, sticky='e')

tipo_menu = ttk.Combobox(frame, textvariable=tipo_var, values=["Entrada Estoque","Saída Estoque","Instalar Sala","Retirar Sala"], state="readonly", width=30)
tipo_menu.grid(row=0, column=1, padx=5, pady=5)
tipo_menu.bind("<<ComboboxSelected>>", atualizar_campos_datas)

modelo_menu = ttk.Combobox(frame, textvariable=modelo_var, values=["Dell","Lenovo"], state="readonly", width=30)
modelo_menu.grid(row=1, column=1, padx=5, pady=5)

ttk.Entry(frame, textvariable=quantidade_var, width=32).grid(row=2, column=1, padx=5, pady=5)
ttk.Entry(frame, textvariable=csp_var, width=32).grid(row=3, column=1, padx=5, pady=5)
ttk.Entry(frame, textvariable=local_var, width=32).grid(row=4, column=1, padx=5, pady=5)

entry_instalacao = ttk.Entry(frame, textvariable=data_instalacao_var, width=32, state="disabled")
entry_instalacao.grid(row=5, column=1, padx=5, pady=5)
entry_retirada = ttk.Entry(frame, textvariable=data_retirada_var, width=32, state="disabled")
entry_retirada.grid(row=6, column=1, padx=5, pady=5)

tk.Button(frame, text="Registrar Movimentação", command=registrar_movimentacao,
          bg="#006298", fg="white", font=("Arial", 10, "bold"), width=35).grid(row=7, column=0, columnspan=2, pady=10)

# Frame Estoque
frame2 = tk.Frame(root, pady=10)
frame2.pack(padx=10, pady=10, fill='both', expand=True)

# Resumo
tk.Label(frame2, text="Resumo de Estoque", font=("Arial", 12, "bold")).pack(anchor='center')
tree = ttk.Treeview(frame2, columns=("Modelo","Quantidade"), show='headings', height=4)
tree.heading("Modelo", text="Modelo")
tree.heading("Quantidade", text="Total em Estoque")
tree.column("Modelo", anchor="center", width=150)
tree.column("Quantidade", anchor="center", width=150)
tree.pack(pady=5, fill='x')

# Detalhes
tk.Label(frame2, text="Detalhes de Movimentações", font=("Arial", 12, "bold")).pack(anchor='center')
tree_detalhe = ttk.Treeview(frame2, columns=("Modelo","Quantidade","CSP","Local",
                                             "Data_Entrada_Estoque","Data_Instalacao_Sala",
                                             "Data_Retirada_Sala","Dias_Na_Sala"), show='headings', height=15)
for col in tree_detalhe["columns"]:
    tree_detalhe.heading(col, text=col)
    tree_detalhe.column(col, anchor="center", width=120)
tree_detalhe.pack(pady=5, fill='both', expand=True)

scrollbar = ttk.Scrollbar(tree_detalhe, orient="vertical", command=tree_detalhe.yview)
tree_detalhe.configure(yscroll=scrollbar.set)
scrollbar.pack(side='right', fill='y')

# Inicializar
atualizar_estoque()
atualizar_campos_datas()
root.mainloop()
