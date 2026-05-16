# WebScraper

Scraper generico em Python para receber uma ou mais URLs, abrir as paginas com Playwright, extrair titulo e texto legivel, dividir o texto em chunks e salvar o resultado em um arquivo JSON.

## Requisitos

- Python 3.9 ou superior
- Acesso a internet para consultar as URLs
- Playwright com navegador Chromium instalado

## Instalacao

Clone ou abra a pasta do projeto e, se quiser, crie um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependencias do projeto:

```powershell
pip install -r requirements.txt
playwright install chromium
```

O comando `playwright install chromium` baixa o navegador usado pelo scraper em modo headless.

## Como usar

Executar scraping passando URLs diretamente:

```powershell
python main.py https://example.com https://www.python.org
```

Passar varias URLs em uma string:

```powershell
python main.py --urls "https://example.com, https://www.python.org"
```

Ler URLs de um arquivo `.txt`, com uma URL por linha:

```powershell
python main.py --file urls.txt
```

Escolher o arquivo JSON de saida:

```powershell
python main.py --file urls.txt --output resultados.json
```

Executar sem salvar arquivo, mostrando apenas o resumo no terminal:

```powershell
python main.py https://example.com --no-save
```

## Opcoes

```text
urls               URLs para realizar scraping.
--urls             URLs separadas por virgula ou linha.
--file             Arquivo .txt com uma URL por linha.
--output           Arquivo JSON de saida. Padrao: scrape_results.json.
--timeout          Timeout por URL em segundos. Padrao: 30.
--workers          Quantidade de threads. Padrao: 5.
--no-save          Nao salva JSON; apenas exibe o resumo no terminal.
```

## Formato da saida

O arquivo JSON gerado possui este formato:

```json
{
  "scraped_count": 1,
  "error_count": 0,
  "results": [
    {
      "url": "https://example.com",
      "ok": true,
      "status_code": 200,
      "title": "Example Domain",
      "text": "Texto extraido da pagina...",
      "chunks": ["Texto extraido da pagina..."],
      "error": null
    }
  ]
}
```

## Observacoes

- URLs sem protocolo recebem `https://` automaticamente.
- O scraper ignora conteudos que nao sejam HTML.
- Tags como `script`, `style`, `nav`, `header` e `footer` sao removidas da extracao.
- Algumas paginas podem bloquear scraping por firewall, captcha, JavaScript obrigatorio ou regras do servidor.
- O Playwright ajuda em paginas renderizadas por JavaScript, mas nao remove bloqueios como captcha, login obrigatorio ou protecoes fortes contra automacao.
- Se aparecer erro como `getaddrinfo failed`, o problema costuma estar relacionado a DNS, conexao de rede ou restricao do ambiente de execucao.

## Validacao

Para verificar se o arquivo principal esta sintaticamente correto:

```powershell
python -m py_compile main.py
```

Para ver a ajuda do CLI:

```powershell
python main.py --help
```
