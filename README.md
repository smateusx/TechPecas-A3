# TechPecas-A3

Banco da loja TechPeças Digital e a aplicação de cadastro, pedido e cancelamento.

## Banco

No MySQL Workbench, nesta ordem:

1. `sql/TechPecas_schema.sql`
2. `sql/02_dml.sql`
3. `sql/03_dql.sql`

## Aplicação

A interface é Streamlit 1.67, com páginas em `app_pages/` e o SQL em `utils/banco.py`.

```bash
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Na barra lateral, informe host, porta, usuário e senha do MySQL. O banco é `techpecas`. Na máquina virtual, troque o host pelo IP da VM. A senha não fica no código.