# BibLivreAuto

Desenvolvido de forma não oficial para a plataforma BibLivre, o BibLivreAuto automatiza o processo de catalogação de acervo. Por meio da leitura de códigos ISBN e processamento de imagens, a ferramenta busca informações bibliográficas e efetua o cadastro automático, otimizando fluxos de trabalho e economizando horas de operação.

BibLivreAuto is an unofficial automation solution designed for the BibLivre cataloging platform. By utilizing ISBN lookup and image processing, it fetches bibliographic information and automates the registration process, significantly streamlining library workflows and reducing manual effort.

## Technologies

- Python
- JSON
- Flet
- Playwright
- Gemini API
- uv

## Características / Features

- Busca informações sobre livros por ISBN usando Open Library, BrasilAPI e Google Books.
- Extrai informações bibliográficas de fotos de fichas de catálogo com a API Gemini.
- Combina dados fotográficos e ISBN para registros de livros mais completos.
- Os pacotes registram informações e permitem que campos individuais sejam revisados antes do registro.
- Registra livros e cópias no BibLivre por meio de um navegador automatizado de dramaturgos.
- Mapeia campos de formulário de catalogação BibLivre e suporta registro automático ou manual.
- Suporta múltiplos registros simultâneos de navegador e um modo de navegador headless.
- Fornece logs de aplicação, configurações configuráveis, texto multilíngue e cores personalizáveis.
---
- Searches for book information by ISBN using Open Library, BrasilAPI, and Google Books.
- Extracts bibliographic information from catalog-card photos with the Gemini API.
- Combines photo and ISBN data for more complete book records.
- Packages book information and allows individual fields to be reviewed before registration.
- Registers books and copies in BibLivre through an automated Playwright browser.
- Maps BibLivre cataloging form fields and supports automatic or manual registration.
- Supports multiple concurrent browser registrations and a headless browser mode.
- Provides application logs, configurable settings, multilingual text, and customizable colors.

## Process and what I learned

That was a great project. I learned about API calls, AI integration, and how to integrate different packages effectively, while improving my project organization and developing fletutility along the way. I also gained experience with GitHub Issues and Projects, simulating a real teamwork workflow.

## Rodando o projeto / Running the Project

1. Clone o repositório / Clone the repository:
```
git clone https://github.com/gabrielpelicerdionizio/BibLivreAuto.git
cd BibLivreAuto
```

2. Tenha as versões mais recentes do `Python 3.13` e do `uv` instaladas / Make sure you have `Python 3.13` and the latest `uv` version installed.

3. Instale as dependências do projeto / Install the project dependencies:
```
uv sync
```

4. Rode o app / Run the application:
```
uv run python -m src.biblivreauto.app
```

## Curiosity

I had previously built a similar version of this automation, so I saw remaking it as a great opportunity to test my new skill, which turned out to be very true.
