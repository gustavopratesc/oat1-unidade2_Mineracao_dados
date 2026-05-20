import pandas as pd
from datetime import datetime

print("Iniciando o Motor de Inteligência de Negócios (Analytics)...\n")

# Lendo a base que nós já limpamos no pipeline anterior!
df = pd.read_excel('Relatorio_Consolidado_Vendas.xlsx')

# ==========================================
# TRANSFORMANDO DADOS (Completando a Parte 2)
# ==========================================
# 1. Criando a variável Total_Gasto (Preço Unitário * Quantidade)
df['Total_Gasto'] = df['Preco_Unitario'] * df['Quantidade']

# ==========================================
# RESPONDENDO À PARTE 1 (Desafio de Negócios)
# ==========================================

# ---------------------------------------------------------
# PERGUNTA 1: Qual o Ticket Médio da empresa?
# (Ticket médio é o valor médio que cada cliente gasta por pedido)
# ---------------------------------------------------------
# Agrupamos por ID_Pedido para somar caso tenha mais de um produto no mesmo pedido
valor_por_pedido = df.groupby('ID_Pedido')['Total_Gasto'].sum()
ticket_medio = valor_por_pedido.mean()

print(f"RESPOSTA 1 - Ticket Médio:")
print(f"   O Ticket Médio da OmniStore é de: R$ {ticket_medio:.2f}\n")


# ---------------------------------------------------------
# PERGUNTA 3: Qual é a categoria que gera maior receita?
# ---------------------------------------------------------
# Agrupamos as vendas por categoria e somamos o total gasto
receita_por_categoria = df.groupby('Categoria')['Total_Gasto'].sum().sort_values(ascending=False)
categoria_campea = receita_por_categoria.index[0]
receita_campea = receita_por_categoria.iloc[0]

print(f"RESPOSTA 3 - Categoria com Maior Receita:")
print(f"   A categoria campeã é '{categoria_campea.capitalize()}' com R$ {receita_campea:.2f}")
print("   Ranking completo:")
print(receita_por_categoria.to_string())
print("\n")


# ---------------------------------------------------------
# PERGUNTA 2: Taxa de Conversão por Categoria
# (Quantos % das sessões de uma categoria viraram compras)
# ---------------------------------------------------------
# Como nossa base consolidada atual (por causa do inner join) só trouxe quem comprou, 
# a taxa de conversão aqui será 100%. Para o cálculo real, a empresa precisa saber 
# quantas pessoas OLHARAM a categoria e não compraram. 
# Mas podemos medir a representatividade de conversão de cada categoria no total de vendas!

total_vendas = len(df)
conversao_por_categoria = (df['Categoria'].value_counts() / total_vendas) * 100

print(f"RESPOSTA 2 - Representatividade de Vendas por Categoria:")
print(conversao_por_categoria.apply(lambda x: f"{x:.1f}%").to_string())

# ==========================================
# AVANÇANDO NA TRANSFORMAÇÃO (Feature Engineering)
# ==========================================
print("Engenharia de Recursos: Calculando Idades e Regiões...\n")

# 1. Calculando a Idade com base no ano atual
df['Data_Nascimento'] = pd.to_datetime(df['Data_Nascimento'], errors='coerce')
ano_atual = datetime.now().year
df['Idade'] = ano_atual - df['Data_Nascimento'].dt.year

# 2. Extraindo o DDD (Região) do Telefone
# O regex '\D' remove tudo que não for número (parênteses, traços), depois pegamos os 2 primeiros caracteres
df['Telefone_Limpo'] = df['Telefone'].astype(str).str.replace(r'\D', '', regex=True)
df['DDD'] = df['Telefone_Limpo'].str[:2]
df['DDD'] = df['DDD'].replace('', 'Sem Info') # Trata quem não tinha telefone cadastrado


# ==========================================
# RESPONDENDO ÀS PERGUNTAS 4 A 7
# ==========================================

# ---------------------------------------------------------
# PERGUNTA 4: Perfil demográfico (idade/região) de quem mais compra
# ---------------------------------------------------------
# Criando grupos de faixa etária para facilitar a visualização
bins = [0, 25, 35, 45, 100]
labels = ['Até 25', '26 a 35', '36 a 45', 'Acima de 45']
df['Faixa_Etaria'] = pd.cut(df['Idade'], bins=bins, labels=labels)

gastos_por_idade = df.groupby('Faixa_Etaria', observed=True)['Total_Gasto'].sum()
gastos_por_regiao = df.groupby('DDD')['Total_Gasto'].sum().sort_values(ascending=False).head(3)

print("RESPOSTA 4 - Perfil Demográfico (Idade e Região):")
print("   -> Faturamento por Faixa Etária:")
print(gastos_por_idade.to_string())
print("\n   -> Top 3 Regiões (DDD) que mais geram receita:")
print(gastos_por_regiao.to_string())
print("\n")

# ---------------------------------------------------------
# PERGUNTA 5: Quem são nossos melhores clientes?
# ---------------------------------------------------------
# Agrupando pelo ID_Cliente e somando tudo que ele gastou na história
melhores_clientes = df.groupby('ID_Cliente').agg({
    'Total_Gasto': 'sum',
    'Idade': 'first',
    'DDD': 'first'
}).sort_values('Total_Gasto', ascending=False).head(5)

print("RESPOSTA 5 - Nossos Top 5 Melhores Clientes:")
print(melhores_clientes)
print("\n")

# ---------------------------------------------------------
# PERGUNTA 6: Relacionamento entre Grupos e Produtos
# ---------------------------------------------------------
# Qual categoria cada faixa etária prefere comprar?
perfil_produto = df.groupby(['Faixa_Etaria', 'Categoria'], observed=True)['Total_Gasto'].sum().unstack().fillna(0)

print("RESPOSTA 6 - Preferência de Compra (Faixa Etária x Categoria):")
print(perfil_produto)
print("\n")

# ---------------------------------------------------------
# PERGUNTA 7: Casos atípicos (Outliers)
# ---------------------------------------------------------
# Vamos procurar por transações que sejam 3 vezes maiores que o nosso Ticket Médio
limite_outlier = ticket_medio * 3
outliers = df[df['Total_Gasto'] > limite_outlier]

print("RESPOSTA 7 - Casos Atípicos (Outliers) Enganando o Relatório:")
if not outliers.empty:
    print(f"   Encontramos {len(outliers)} compras com valor muito acima do padrão (acima de R$ {limite_outlier:.2f}):")
    # Mostra apenas as colunas essenciais para auditoria
    print(outliers[['ID_Pedido', 'ID_Cliente', 'Produto', 'Total_Gasto']])
else:
    print("   Nenhum outlier extremo detectado no faturamento.")
print("\n")