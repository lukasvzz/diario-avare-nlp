# Diário Oficial Inteligente de Avaré

**Disciplina:** Redes Neurais e IA Aplicada — FEAP  
**Grupo:** _____ | **Turma:** _____  
**Integrantes:** _____________________

Aplicação Python que coleta, organiza e classifica automaticamente publicações do Diário Oficial do Município de Avaré.

## Estrutura do projeto

```
diario-avare-nlp/
├── data/
│   ├── raw/              # Documentos brutos baixados
│   ├── processed/        # Dados após limpeza
│   └── diario_avare.csv  # Lista de publicações (Etapa 1)
├── notebooks/
│   ├── 01_exploracao_site.ipynb
│   ├── 02_limpeza_textos.ipynb
│   └── 03_modelo_classificacao.ipynb
├── src/
│   ├── scraper.py        # Coletor principal (Etapa 1)
│   ├── extract_text.py   # Extração de texto dos atos (Etapa 2)
│   ├── preprocess.py     # Limpeza e normalização (Etapa 2)
│   ├── dataset.py        # Dataset PyTorch (Etapa 3)
│   ├── model.py          # Arquitetura da rede neural (Etapa 4)
│   └── train.py          # Treinamento e avaliação (Etapa 4)
├── requirements.txt
├── relatorio_exploracao.md
└── README.md
```

## Como rodar

```bash
# 1. Clone o repositório
git clone https://github.com/SEU-GRUPO/diario-avare-nlp.git
cd diario-avare-nlp

# 2. Crie e ative o ambiente virtual
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o coletor
python src/scraper.py
```

O CSV será gerado em `data/diario_avare.csv`.

## Fonte dos dados

- Site: https://imprensaoficialmunicipal.com.br/avare
- Plataforma: DiOE — P&P Colibri
- Referência: https://github.com/netoferraz/acordaos-tcu
