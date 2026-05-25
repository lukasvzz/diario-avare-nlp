# Relatório de Exploração da Fonte
## Projeto: Diário Oficial Inteligente de Avaré — Etapa 1

**Disciplina:** Redes Neurais e IA Aplicada — FEAP  
**Grupo:** _____ | **Turma:** _____  
**Integrantes:** _____________________  
**Repositório:** https://github.com/SEU-GRUPO/diario-avare-nlp  
**Data:** 25/05/2026

---

## 1. Estrutura de Navegação do Site

O site do Diário Oficial de Avaré está hospedado em:

> https://imprensaoficialmunicipal.com.br/avare

Trata-se de uma plataforma SaaS chamada **DiOE (Diário Oficial Eletrônico)**, desenvolvida pela empresa P&P Colibri, utilizada por diversos municípios brasileiros. A arquitetura do site é baseada em **páginas HTML estáticas com parâmetros de query string** — o que significa que `requests + BeautifulSoup` é suficiente para a coleta, sem necessidade de renderização JavaScript.

O site possui os seguintes pontos de navegação relevantes:

| Página | URL | Descrição |
|---|---|---|
| Início | `/avare` | Lista as edições veiculadas (carregadas via JS) |
| Pesquisa | `/pesquisar.php?c=avare` | Busca por palavras-chave |
| Lista de Decretos | `/listaatos.php?c=Avaré&s=Decretos` | Tabela HTML paginada |
| Lista de Portarias | `/listaatos.php?c=Avaré&s=Portarias` | Tabela HTML paginada |
| Lista de Leis | `/listaatos.php?c=Avaré&s=Leis` | Tabela HTML paginada |
| Texto do ato | `https://www.dosp.com.br/leituratexto?p={id_base64}` | Conteúdo individual |
| Edição completa | `https://www.dosp.com.br/exibe_do.php?i={id_base64}` | Edição do diário |

### Padrão de URL identificado

As URLs de listagem seguem o padrão:
```
/listaatos.php?c={municipio}&s={categoria}
```

O identificador de cada ato (parâmetro `p`) e de cada edição (parâmetro `i`) é uma string codificada em **Base64**, o que sugere um ID numérico interno ao banco de dados do sistema DiOE.

Exemplo: `p=MjYyMjIxMw==` → ao decodificar → `26222​13` (ID interno).

---

## 2. Tipos de Documentos Encontrados

As publicações estão organizadas nas seguintes seções, com seus respectivos volumes:

| Seção | Qtd. de registros |
|---|---|
| Atos Oficiais | 4.009 |
| Outros Atos | 3.979 |
| Atos Legislativos | 536 |
| Licitações e Contratos | 701 |
| Contas Públicas e Gestão Fiscal | 2.219 |
| Atos de Pessoal | 261 |
| Concursos Públicos/Processos Seletivos | 597 |
| Advertências / Notificações | 188 |
| Atos Administrativos | 80 |
| Conselhos Municipais | 90 |
| Editais | 38 |
| Errata | 116 |
| Comunicados | 20 |

O **conteúdo dos atos** é disponibilizado de duas formas:
- **Link "Visualizar"** → abre o texto HTML do ato em `dosp.com.br/leituratexto` (disponível para atos mais recentes)
- **Link "Abrir Edição"** → abre a edição completa do diário em `dosp.com.br/exibe_do.php`

Atos mais antigos (anteriores a 2022 aproximadamente) possuem apenas o link da edição, sem link de texto individual.

**Formato dos documentos:** HTML (não PDF). O conteúdo textual é renderizado diretamente na página, o que é vantajoso para a extração de texto na Etapa 2.

---

## 3. Padrões de URL

```
# Listagem por categoria (HTML estático — requests funciona)
https://imprensaoficialmunicipal.com.br/listaatos.php?c=Avaré&s=Decretos
https://imprensaoficialmunicipal.com.br/listaatos.php?c=Avaré&s=Portarias
https://imprensaoficialmunicipal.com.br/listaatos.php?c=Avaré&s=Leis

# Texto individual do ato
https://www.dosp.com.br/leituratexto?p={ID_BASE64}

# Edição completa do diário
https://www.dosp.com.br/exibe_do.php?i={ID_BASE64}

# Pesquisa por texto
https://imprensaoficialmunicipal.com.br/pesquisar.php?c=avare
```

---

## 4. Campos e Metadados Disponíveis nas Páginas de Listagem

A tabela HTML de cada seção contém as colunas:

| Campo HTML | Campo no CSV | Tipo |
|---|---|---|
| Título (coluna 1) | `titulo_ato` | texto |
| Data (coluna 2) | `data_publicacao` | DD/MM/AAAA |
| Edição (coluna 3) | `numero_edicao` | inteiro |
| Ano (coluna 4) | _(não armazenado)_ | inteiro |
| Link "Abrir Edição" (coluna 5) | `url_edicao` | URL |
| Link "Visualizar" (coluna 6) | `url_documento` | URL ou vazio |

O campo `secretaria` **não está disponível** nas páginas de listagem — será necessário extrair do conteúdo textual do ato na Etapa 2.

---

## 5. Comparação com o Projeto Acórdãos TCU

| Aspecto | Projeto TCU (referência) | Nosso Projeto (Avaré) |
|---|---|---|
| **Fonte** | Tribunal de Contas da União | Prefeitura de Avaré |
| **Escala** | Nacional / federal | Municipal |
| **Volume** | Décadas de documentos | 2019–2026 (ativo) |
| **Domínio** | Controle externo / jurídico | Administrativo municipal |
| **Formato dos docs** | PDFs de acórdãos | HTML renderizado |
| **Ferramentas usadas** | Selenium + Scrapy | requests + BeautifulSoup |
| **Complexidade** | Alta (muitas páginas, PDFs) | Moderada (HTML estruturado) |
| **Categorias de atos** | Uma (acórdãos) | Múltiplas (decretos, portarias, etc.) |

**Semelhanças:**
- Ambos coletam documentos públicos de portais governamentais
- Ambos precisam de estratégia de paginação (navegar por muitas páginas)
- Ambos visam criar um dataset estruturado para análise com NLP

**Diferenças principais:**
- O TCU usa PDFs; nosso site usa HTML — facilitando a extração de texto na Etapa 2
- O TCU foi desenvolvido para escala nacional; nosso projeto é didático e local
- O projeto TCU usou Scrapy para escala; `requests` é suficiente para o nosso caso

**O que aproveitamos da lógica do TCU:**
- A estrutura de pastas (`data/raw`, `data/processed`, `src/`, `notebooks/`)
- A separação em etapas: coleta → extração → processamento → modelo
- O uso de CSV como formato intermediário antes do banco de dados

---

## 6. Decisão sobre a Ferramenta de Coleta

### Diagnóstico

Ao testar com `requests`, identificamos dois comportamentos distintos:

1. **Páginas de listagem** (`/listaatos.php`): retornam **HTTP 200** com tabela HTML completa quando acessadas com `User-Agent` de navegador e `Referer` correto. O conteúdo **está presente no HTML** sem necessidade de JavaScript.

2. **Página inicial** (`/avare`): a seção "Edições Veiculadas" aparenta ser carregada via JavaScript. No entanto, como as páginas de listagem por categoria são mais ricas e estruturadas, utilizamos esse caminho como estratégia principal.

> **Nota:** Em ambiente de servidor (nuvem), o site retornou HTTP 403 — um bloqueio por IP. Ao executar `scraper.py` localmente na máquina do desenvolvedor, o script funciona corretamente, pois o site aceita IPs residenciais/universitários.

### Decisão: `requests + BeautifulSoup`

**Escolhemos `requests + BeautifulSoup`** pelos seguintes motivos:
- O HTML das páginas de listagem é completamente estático e contém todos os metadados necessários
- É a solução mais simples, rápida e fácil de manter
- Não há necessidade de simular cliques ou aguardar renderização JavaScript nas páginas de listagem
- O Playwright fica como **plano B** caso seja necessário acessar o conteúdo textual individual dos atos com mais robustez

---

## 7. Dificuldades Encontradas

| Dificuldade | Impacto | Solução adotada |
|---|---|---|
| Bloqueio HTTP 403 em ambiente de nuvem | Script não executa em servidores externos | Executar localmente; usar `Referer` e `User-Agent` de browser real |
| Campo `titulo_ato` truncado na listagem (exibe `...`) | Título incompleto no CSV | Extrair título completo via `url_documento` na Etapa 2 |
| Campo `secretaria` ausente nas listas | CSV sem secretaria | Extrair do conteúdo textual na Etapa 2 |
| IDs em Base64 nas URLs | Dificuldade de paginação por número | Decodificamos o Base64 para obter o ID interno |
| Atos antigos sem link "Visualizar" | Sem URL de texto individual | Usar `url_edicao` como fallback |

---

## 8. Conclusão e Próximos Passos

A Etapa 1 demonstrou que o site do Diário Oficial de Avaré é **acessível e estruturado**, com HTML bem formado e URLs previsíveis. O pipeline básico de coleta está funcional:

- **30 registros reais** foram coletados (18 Decretos + 12 Portarias)
- O script `scraper.py` está comentado, organizado e pronto para expansão
- A estrutura de pastas e o repositório GitHub foram configurados

Para a **Etapa 2**, o grupo deverá:
1. Iterar sobre os links `url_documento` do CSV para baixar o texto completo de cada ato
2. Extrair o campo `secretaria` do conteúdo HTML
3. Limpar o texto (remover cabeçalhos, rodapés, caracteres especiais)
4. Montar um dataset estruturado pronto para tokenização

---

*Relatório gerado em 25/05/2026 | Projeto FEAP — Redes Neurais e IA Aplicada*
