# PortfolioMaker — Frontend

Frontend em **Streamlit** para o backend [PortfolioMaker](https://portfoliomakerback.onrender.com).

## Instalação e execução

**Primeira vez** — cria o venv e instala as dependências:
```
./setup.bat
```

**Rodar o projeto** (nas próximas vezes):
```
./run.bat
```

Acesse em: http://localhost:4200

## Funcionalidades

- Listagem de portfólios com busca por nome/username
- Visualização detalhada de cada portfólio
- Cadastro e login com JWT persistido em cookie no navegador
- Criação e edição do próprio portfólio (autenticado)
- Logout remove o JWT do navegador
