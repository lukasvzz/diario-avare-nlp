"""
scraper.py — Coletor do Diário Oficial de Avaré
Projeto: Diário Oficial Inteligente de Avaré
Disciplina: Redes Neurais e IA Aplicada — FEAP
Etapa 1: Exploração e Coleta

Estratégia adotada:
    O site https://imprensaoficialmunicipal.com.br/avare disponibiliza
    endpoints HTML estáticos com listagem de atos por categoria
    (Decretos, Portarias, Leis). O requests + BeautifulSoup é suficiente
    — não há JavaScript dinâmico bloqueando o conteúdo nas páginas de
    listagem. O conteúdo individual de cada ato fica em dosp.com.br.

Uso:
    python src/scraper.py
"""

import time
import re
import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

# ── Configurações gerais ──────────────────────────────────────────────────────
BASE_URL = "https://imprensaoficialmunicipal.com.br"
MUNICIPIO = "Avaré"

# Seções disponíveis no menu "Listar Atos"
SECOES = {
    "Decretos":  f"{BASE_URL}/listaatos.php?c={MUNICIPIO}&s=Decretos",
    "Portarias": f"{BASE_URL}/listaatos.php?c={MUNICIPIO}&s=Portarias",
    "Leis":      f"{BASE_URL}/listaatos.php?c={MUNICIPIO}&s=Leis",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ProjetoFEAP-Avare/1.0; +https://github.com/seu-grupo/diario-avare-nlp)"
}

SLEEP_ENTRE_REQUESTS = 1.5  # segundos — evita sobrecarregar o servidor
OUTPUT_CSV = "data/diario_avare.csv"


# ── Funções auxiliares ────────────────────────────────────────────────────────

def fazer_requisicao(url: str) -> BeautifulSoup | None:
    """Faz uma requisição HTTP e retorna um objeto BeautifulSoup.
    
    Retorna None em caso de erro, sem interromper o programa.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()  # lança exceção para códigos 4xx/5xx
        print(f"  [OK] Status {response.status_code} — {url}")
        return BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.HTTPError as e:
        print(f"  [ERRO HTTP] {e} — {url}")
    except requests.exceptions.Timeout:
        print(f"  [TIMEOUT] Requisição demorou demais — {url}")
    except requests.exceptions.RequestException as e:
        print(f"  [ERRO] {e} — {url}")
    return None


def converter_data(data_str: str) -> str:
    """Converte data no formato DD/MM/AAAA para AAAA-MM-DD (ISO 8601)."""
    try:
        return datetime.strptime(data_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
    except ValueError:
        return data_str.strip()  # devolve como veio se não conseguir converter


def extrair_id_edicao(url_edicao: str) -> str:
    """Extrai o parâmetro 'i' da URL da edição.
    
    Ex.: https://www.dosp.com.br/exibe_do.php?i=ODE3ODM2  →  ODE3ODM2
    """
    match = re.search(r"[?&]i=([^&]+)", url_edicao)
    return match.group(1) if match else ""


def extrair_id_texto(url_texto: str) -> str:
    """Extrai o parâmetro 'p' da URL do texto do ato.
    
    Ex.: https://www.dosp.com.br/leituratexto?p=MjYyMjIxMw==  →  MjYyMjIxMw==
    """
    match = re.search(r"[?&]p=([^&]+)", url_texto)
    return match.group(1) if match else ""


# ── Coleta principal ──────────────────────────────────────────────────────────

def coletar_atos_por_secao(nome_secao: str, url_secao: str, limite: int = 30) -> list[dict]:
    """Coleta os atos de uma seção (Decretos, Portarias, Leis).
    
    Args:
        nome_secao: Nome da seção (ex: "Decretos").
        url_secao:  URL da página de listagem.
        limite:     Número máximo de registros a coletar desta seção.

    Returns:
        Lista de dicionários com os campos de cada publicação.
    """
    print(f"\n[→] Coletando seção: {nome_secao}")
    soup = fazer_requisicao(url_secao)
    if not soup:
        return []

    # A tabela principal contém colunas: Título | Data | Edição | Ano | Diário Oficial | Texto
    tabela = soup.find("table")
    if not tabela:
        print(f"  [AVISO] Tabela não encontrada na seção {nome_secao}.")
        return []

    linhas = tabela.find_all("tr")[1:]  # pula o cabeçalho
    publicacoes = []

    for i, linha in enumerate(linhas):
        if i >= limite:
            break

        colunas = linha.find_all("td")
        if len(colunas) < 4:
            continue  # linha incompleta, pula

        # ── Extração dos campos ──────────────────────────────────────────────
        titulo_raw = colunas[0].get_text(strip=True)
        data_raw   = colunas[1].get_text(strip=True)
        edicao_raw = colunas[2].get_text(strip=True)
        # ano        = colunas[3].get_text(strip=True)  # disponível se necessário

        # URL da edição completa (coluna 4)
        link_edicao = colunas[4].find("a") if len(colunas) > 4 else None
        url_edicao  = link_edicao["href"] if link_edicao else ""

        # URL do texto individual do ato (coluna 5, nem sempre presente)
        link_texto = colunas[5].find("a") if len(colunas) > 5 else None
        url_texto  = link_texto["href"] if link_texto else ""

        # ── Monta o registro ─────────────────────────────────────────────────
        publicacoes.append({
            "data_publicacao": converter_data(data_raw),
            "numero_edicao":   edicao_raw,
            "titulo_ato":      titulo_raw,
            "tipo_ato":        nome_secao,
            "url_documento":   url_texto if url_texto else url_edicao,
            "secretaria":      "",  # não disponível nas páginas de listagem
            "url_edicao":      url_edicao,
            "id_edicao":       extrair_id_edicao(url_edicao),
            "id_texto":        extrair_id_texto(url_texto),
        })

        # Pausa entre linhas (cada linha não gera nova requisição, mas mantemos
        # boa prática caso o loop seja expandido para buscar conteúdo textual)
        time.sleep(0.05)

    print(f"  [✓] {len(publicacoes)} registros coletados de '{nome_secao}'.")
    return publicacoes


def coletar_todas_secoes(limite_por_secao: int = 30) -> pd.DataFrame:
    """Percorre todas as seções configuradas e consolida o resultado.
    
    Args:
        limite_por_secao: Máximo de registros por seção.

    Returns:
        DataFrame consolidado com todas as publicações.
    """
    todas = []

    for nome, url in SECOES.items():
        registros = coletar_atos_por_secao(nome, url, limite=limite_por_secao)
        todas.extend(registros)
        time.sleep(SLEEP_ENTRE_REQUESTS)  # pausa entre seções

    return pd.DataFrame(todas)


# ── Execução ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("Coletor do Diário Oficial de Avaré — Etapa 1")
    print(f"Início: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    df = coletar_todas_secoes(limite_por_secao=30)

    if df.empty:
        print("\n[ERRO] Nenhuma publicação coletada. Verifique a conexão.")
    else:
        # Remove duplicatas eventuais (mesmo ato em edições diferentes)
        df.drop_duplicates(subset=["titulo_ato", "data_publicacao"], inplace=True)
        df.sort_values("data_publicacao", ascending=False, inplace=True)
        df.reset_index(drop=True, inplace=True)

        df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")

        print(f"\n{'=' * 60}")
        print(f"[✓] {len(df)} publicações salvas em '{OUTPUT_CSV}'")
        print(f"Fim:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        print("\nPrimeiras linhas do CSV:")
        print(df[["data_publicacao", "numero_edicao", "titulo_ato", "tipo_ato"]].head(10).to_string(index=False))
