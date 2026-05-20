import pandas as pd
import numpy as np

print("🚀 Iniciando o processamento avançado do pipeline de dados...\n")

def extrair_dados_limpos(caminho):
    df = pd.read_excel(caminho)
    if len(df.columns) == 1 and ',' in str(df.columns[0]):
        nomes_reais = df.columns[0].split(',')
        df = df.iloc[:, 0].str.split(',', expand=True)
        df.columns = nomes_reais
    return df

# ==========================================
# 1. EXTRAÇÃO E HIGIENIZAÇÃO
# ==========================================
print("Lendo os arquivos Excel...")
df_clientes = extrair_dados_limpos('Base de Dados 1- Cadastro de Clientes.xlsx')
df_sessoes = extrair_dados_limpos('Base de Dados 2- Acessos e Compras no Site.xlsx')
df_pedidos = extrair_dados_limpos('Base de Dados 3- Detalhes dos Pedidos.xlsx')

df_clientes.columns = df_clientes.columns.str.strip()
df_sessoes.columns = df_sessoes.columns.str.strip()
df_pedidos.columns = df_pedidos.columns.str.strip()

print("Tratando valores nulos e inconsistências...")
df_clientes = df_clientes.replace('NA', np.nan)
df_sessoes = df_sessoes.replace('NA', np.nan)
df_pedidos = df_pedidos.replace('NA', np.nan)

df_sessoes['Valor_Carrinho'] = pd.to_numeric(df_sessoes['Valor_Carrinho'], errors='coerce').fillna(0.0)

# ==========================================
# 2. TRANSFORMAÇÃO E GARANTIA DE CHAVE ÚNICA (A SOLUÇÃO)
# ==========================================
print("Padronizando dados textuais para a junção...")
df_clientes['Nome'] = df_clientes['Nome'].astype(str).str.lower().str.strip()
df_sessoes['Nome_Cliente'] = df_sessoes['Nome_Cliente'].astype(str).str.lower().str.strip()

print("Removendo clientes duplicados na base de origem...")
# O segredo: Se o Nome for igual, mantém só o primeiro ID (first) e joga os clones fora
df_clientes = df_clientes.drop_duplicates(subset=['Nome'], keep='first')

# ==========================================
# 3. JUNÇÃO E CARGA
# ==========================================
print("Cruzando as bases de dados...")
df_pedidos_sessoes = pd.merge(df_pedidos, df_sessoes, on='ID_Sessao', how='inner')

df_final = pd.merge(
    df_pedidos_sessoes, 
    df_clientes, 
    left_on='Nome_Cliente', 
    right_on='Nome', 
    how='left'
)

df_final = df_final.drop(columns=['Nome'])

# Camada final de segurança contra duplicações acidentais no pedido
df_final = df_final.drop_duplicates(subset=['ID_Pedido'], keep='first')

print("Exportando a visão consolidada...")
df_final.to_excel('Relatorio_Consolidado_Vendas.xlsx', index=False)

print("\n✅ Sucesso absoluto! Pipeline executado e Explosão Cartesiana neutralizada.")