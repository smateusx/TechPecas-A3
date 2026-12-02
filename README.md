# TechPecas-A3

Banco da loja TechPeças Digital e a aplicação de cadastro, pedido e cancelamento.

## Banco

No MySQL Workbench, nesta ordem:

1. `sql/TechPecas_schema.sql`
2. `sql/02_dml.sql`
3. `sql/03_dql.sql`
4. `sql/04_testes_validacao.sql` (cria a procedure; depois execute `CALL sp_testes_integridade();`)

## Aplicação

A interface é Streamlit 1.67, com páginas em `app_pages/` e o SQL em `utils/banco.py`.

```bash
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Na barra lateral, informe host, porta, usuário e senha do MySQL. O banco é `techpecas`. Na máquina virtual, troque o host pelo IP da VM. A senha não fica no código.

## Acesso à máquina virtual

A máquina virtual Ubuntu Server com MariaDB está disponível para os integrantes do projeto.

**Arquivo:** servidor-banco.ova  
**Formato:** OVA  
**Virtualizador:** Oracle VirtualBox  
**Sistema operacional:** Ubuntu Server  
**Banco de dados:** MariaDB 11.8.6  
**Porta:** 3306

### Download da máquina virtual

[Baixar máquina virtual pelo Google Drive](https://drive.google.com/file/d/1X03FoJ_zmf5NkjCaGgwqGH7EcIV69Ti2/view?usp=sharing)

## Material para defesa e estudo

| Arquivo | Descrição |
| -------- | ---------- |
| [Resumo_Preparacao_Professor.txt](docs/Resumo_Preparacao_Professor.txt) | Back, front, banco, CRUD e perguntas do professor |
| [Guia_Apresentacao.md](docs/Guia_Apresentacao.md) | Roteiro da demonstração na aula |

Link direto para baixar o resumo (TXT):  
https://github.com/smateusx/TechPecas-A3/raw/main/docs/Resumo_Preparacao_Professor.txt
