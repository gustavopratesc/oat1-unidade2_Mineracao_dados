import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix, classification_report

print("🧠 Iniciando o Motor Preditivo (Machine Learning)...\n")

# ==========================================
# 0. A NOSSA FUNÇÃO SALVADORA (Reutilização de Arquitetura)
# ==========================================
def extrair_dados_limpos(caminho):
    df = pd.read_excel(caminho)
    if len(df.columns) == 1 and ',' in str(df.columns[0]):
        nomes_reais = df.columns[0].split(',')
        df = df.iloc[:, 0].str.split(',', expand=True)
        df.columns = nomes_reais
    return df

# ==========================================
# PASSO 1 e 2: PREPARAÇÃO E ENGENHARIA DE FEATURES
# ==========================================
# Agora sim, lendo a base com a nossa função anti-falhas
df = extrair_dados_limpos('Base de Dados 2- Acessos e Compras no Site.xlsx')

# Higienização
df.columns = df.columns.str.strip()
df = df.replace('NA', np.nan)
df['Valor_Carrinho'] = pd.to_numeric(df['Valor_Carrinho'], errors='coerce').fillna(0.0)

# Criando a Variável Alvo (Target): 1 para Sim, 0 para Nao
df['Alvo'] = df['Compra_Finalizada'].str.strip().str.capitalize().map({'Sim': 1, 'Nao': 0})
df = df.dropna(subset=['Alvo']) 

# Engenharia de Features: Transformando tempo de navegação em minutos matemáticos
df['Horario_Inicio'] = pd.to_datetime(df['Horario_Inicio'], format='%H:%M:%S', errors='coerce')
df['Horario_Termino'] = pd.to_datetime(df['Horario_Termino'], format='%H:%M:%S', errors='coerce')
df['Tempo_Sessao_Minutos'] = (df['Horario_Termino'] - df['Horario_Inicio']).dt.total_seconds() / 60

# Garantindo que nenhum tempo ficou vazio (NaN quebra o modelo matemático)
df['Tempo_Sessao_Minutos'] = df['Tempo_Sessao_Minutos'].fillna(0)

# O que o modelo vai estudar (X) e o que ele vai tentar adivinhar (y)
X = df[['Valor_Carrinho', 'Tempo_Sessao_Minutos']]
y = df['Alvo']

# ==========================================
# PASSO 3: TREINAMENTO DO MODELO
# ==========================================
X_treino, X_teste, y_treino, y_teste = train_test_split(X, y, test_size=0.3, random_state=42)

# Criando e treinando a Árvore de Decisão
modelo = DecisionTreeClassifier(max_depth=3, random_state=42)
modelo.fit(X_treino, y_treino)

# Realizando as previsões
previsoes = modelo.predict(X_teste)

# ==========================================
# AVALIAÇÃO E MATRIZ DE CONFUSÃO
# ==========================================
print("📊 Resultados do Modelo de Classificação:\n")

matriz = confusion_matrix(y_teste, previsoes)
print("Matriz de Confusão:")
print(f"Verdadeiros Negativos (Acertou quem NÃO comprou): {matriz[0][0]}")
print(f"Falsos Positivos (Errou: Achou que ia comprar, mas NÃO comprou): {matriz[0][1]}")
print(f"Falsos Negativos (Errou: Achou que não ia comprar, mas COMPROU): {matriz[1][0]}")
print(f"Verdadeiros Positivos (Acertou quem COMPROU): {matriz[1][1]}\n")

print("Relatório de Classificação:")
print(classification_report(y_teste, previsoes))