import pandas as pd
import numpy as np
import datetime

# --- PARÂMETROS DA SIMULAÇÃO ---
DIAS_SIMULACAO = 7
INTERVALO_MINUTOS = 15
DATA_INICIO = datetime.datetime(2025, 10, 6) # Uma segunda-feira

# IDs dos sensores
SENSORES_TEMP = ['TEMP_SALA_A', 'TEMP_SALA_B']
SENSORES_LUZ = ['LUZ_SALA_A', 'LUZ_SALA_B']
SENSORES_OCUP = ['OCUP_SALA_A', 'OCUP_SALA_B']

# --- FUNÇÕES DE GERAÇÃO DE DADOS LÓGICOS ---

# Função para simular temperatura com variação diária (mais frio à noite)
def gerar_temperatura(hora):
    # Simula um ciclo senoidal: temp mínima às 4h, máxima às 16h
    temp_base = 22
    variacao_diaria = 3 * np.sin((hora - 10) * np.pi / 12)
    ruido = np.random.normal(0, 0.2)
    return round(temp_base + variacao_diaria + ruido, 2)

# Função para simular luminosidade (zero à noite, varia durante o dia)
def gerar_luminosidade(hora, dia_semana):
    if 7 <= hora <= 18 and dia_semana < 5: # Horário comercial, Seg-Sex
        # Simula variação com nuvens
        luz_max = 800
        variacao = luz_max * np.sin((hora - 7) * np.pi / 11)
        ruido = np.random.normal(0, 50)
        return max(0, round(variacao + ruido, 0))
    return 0 # Escuro fora do horário comercial

# Função para simular ocupação (maior em horário comercial)
def gerar_ocupacao(hora, dia_semana):
    # Dia de semana e horário comercial
    if dia_semana < 5 and 8 <= hora <= 17:
        # 85% de chance de estar ocupado
        return 1 if np.random.rand() < 0.85 else 0
    # Horário de almoço
    elif dia_semana < 5 and (hora == 12 or hora == 13):
        # 30% de chance de estar ocupado
        return 1 if np.random.rand() < 0.30 else 0
    # Fim de semana
    else:
        # 5% de chance de estar ocupado (limpeza, etc.)
        return 1 if np.random.rand() < 0.05 else 0

# --- ESTRUTURA PRINCIPAL DO SCRIPT ---

print("Iniciando a simulação de dados do Smart Office...")

# Gerar a série de timestamps
num_registros = int(DIAS_SIMULACAO * 24 * (60 / INTERVALO_MINUTOS))
timestamps = pd.to_datetime([DATA_INICIO + datetime.timedelta(minutes=x*INTERVALO_MINUTOS) for x in range(num_registros)])

lista_de_dados = []

# Loop principal para gerar dados
for ts in timestamps:
    hora = ts.hour
    dia_semana = ts.weekday() # 0 = Segunda, 6 = Domingo

    # Gerar dados para cada tipo de sensor
    for sensor_id in SENSORES_TEMP:
        valor = gerar_temperatura(hora)
        lista_de_dados.append([ts, sensor_id, valor])

    for sensor_id in SENSORES_LUZ:
        valor = gerar_luminosidade(hora, dia_semana)
        lista_de_dados.append([ts, sensor_id, valor])

    for sensor_id in SENSORES_OCUP:
        valor = gerar_ocupacao(hora, dia_semana)
        lista_de_dados.append([ts, sensor_id, valor])

# Criar o DataFrame final
df = pd.DataFrame(lista_de_dados, columns=['timestamp', 'sensor_id', 'valor'])

# Salvar em CSV
nome_arquivo = 'smart_office_data.csv'
df.to_csv(nome_arquivo, index=False)

print(f"Simulação concluída! Arquivo '{nome_arquivo}' gerado com {len(df)} registros.")
print("\nAmostra dos dados gerados:")
print(df.head())