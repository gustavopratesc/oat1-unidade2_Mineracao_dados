import pandas as pd

print("🔍 Iniciando inspeção forense dos dados...\n")

# Lendo apenas a base problemática
df_sessoes = pd.read_excel('Base de Dados 2- Acessos e Compras no Site.xlsx')

print("--- COLUNAS QUE O PANDAS ESTÁ ENXERGANDO ---")
# O comando tolist() mostra exatamente a lista de strings como o Python a vê
print(df_sessoes.columns.tolist())

print("\n--- PRIMEIRAS 3 LINHAS DOS DADOS ---")
print(df_sessoes.head(3))