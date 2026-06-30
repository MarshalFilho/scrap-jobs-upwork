# Extrator e Categorizador de Vagas do Upwork

Este projeto ajuda você a extrair vagas de emprego salvas em HTML diretamente da página de busca do Upwork, organizar em categorias inteligentes (priorizando **Scraping** e **Power BI**) e exportar os dados em formato **JSON** e **Excel (.xlsx)** com cálculos de orçamento mínimo, máximo e médio.

Temos duas soluções prontas na pasta para você escolher a que preferir usar:

---

## Solução 1: Conversor Visual (Recomendado - Sem Instalação)

Ideal para uso imediato sem precisar configurar o Python ou instalar bibliotecas.

### Como usar:
1. Abra o arquivo **`conversor.html`** dando dois cliques nele. Ele abrirá no seu navegador de internet (Chrome, Edge, etc.).
2. Salve a sua página de vagas do Upwork pressionando `Ctrl + S` no navegador e salve como **"Página Web, Somente HTML"** (com o nome `primeira pagina.html`).
3. Arraste esse arquivo `primeira pagina.html` para a área de upload no conversor aberto ou clique para selecioná-lo.
4. O painel mostrará instantaneamente:
   - Estatísticas de quantidade de vagas.
   - Médias de taxas horárias e orçamentos fixos.
   - Listagem interativa com filtros de categorias por abas.
5. Clique em **"Exportar Excel (.xlsx)"** para fazer o download da planilha estruturada ou em **"Baixar JSON"** para obter o JSON.

---

## Solução 2: Scripts em Python

Para rodar os scripts localmente por linha de comando/terminal.

### Requisitos:
1. Ter o **Python** instalado (baixe em [python.org](https://www.python.org/downloads/)).
2. Instalar as bibliotecas necessárias abrindo o prompt de comando (cmd) ou PowerShell na pasta do projeto e rodando:
   ```bash
   pip install -r requirements.txt
   ```

### Como rodar:
1. Salve as páginas de vagas do Upwork (pressione `Ctrl + S` e escolha **"Página Web, Somente HTML"**) dentro da pasta **`paginas`** (ex: `pagina1.html`, `pagina2.html`, etc.).
2. Rode o primeiro script para processar todos os arquivos da pasta, remover duplicatas e gerar o JSON:
   ```bash
   python parse_html.py
   ```
   Isso criará o arquivo **`vagas.json`**.
3. Rode o segundo script para processar o JSON e criar a planilha Excel:
   ```bash
   python generate_excel.py
   ```
   Isso criará o arquivo **`vagas_upwork.xlsx`** com abas divididas por categoria e o resumo estatístico.

