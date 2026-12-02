# Guia para apresentar o TechPeças Digital

Roteiro para demonstração na A3 (VirtualBox, banco, interface e CRUD).

## 1. Antes da aula (checklist)

1. **VirtualBox** aberto com a VM **servidor-banco** ligada (janela do Ubuntu visível).
2. No Windows, ping em `192.168.56.101` responde.
3. Porta **3306** aceita conexão (DBeaver ou botão **Testar conexão** no app).
4. App:
   ```powershell
   cd C:\Users\teu02\TechPecas-A3
   .\.venv\Scripts\activate
   streamlit run streamlit_app.py
   ```
   Abrir **http://localhost:8501**.
5. Na barra lateral: host `192.168.56.101`, porta `3306`, usuário `aluno`, senha do MariaDB. Banco sempre **techpecas**.

Se o Chrome pedir tradução depois de atualizar o Streamlit no venv, rode uma vez:

```powershell
.\scripts\corrigir-idioma-streamlit.ps1
```

## 2. O que falar em 2 minutos

- Cenário: loja **TechPeças Digital** (e-commerce de peças de PC).
- Banco **MariaDB** na VM (edital pede VirtualBox).
- **15 tabelas**, modelo no Workbench / DER em `docs/`.
- Interface **Streamlit**: consultas e cadastros alinhados às regras de negócio (transações, cancelamento lógico, preço no momento da venda).

## 3. Roteiro da demonstração (10–15 min)

### 3.1 Dashboard (página inicial)

- Mostrar **clientes**, **pedidos** (sem cancelados), **faturamento**, itens **abaixo do mínimo**.
- Gráfico de pedidos por **status** e tabelas resumo.

### 3.2 Menu hambúrguer

| Tela | O que demonstrar |
|------|-------------------|
| **Pedidos** | Filtro por status e data; total da lista; **cancelar** (confirmação) e estoque reservado volta. |
| **Cadastrar cliente** | Nome, CPF, e-mail, senha, telefone, endereço; tudo grava junto ou nada grava. |
| **Novo pedido** | Cliente + endereço dele; quantidades limitadas ao **estoque livre**; total ao vivo; reserva estoque. |
| **Produtos e estoque** | Tabela do catálogo; **Ajustar estoque** (entrada/saída no disponível). |

### 3.3 Fluxo completo sugerido

1. **Cadastrar cliente** (dados de exemplo ou cliente da equipe).
2. **Novo pedido** para esse cliente: 1 ou 2 produtos; observar **reservada** na tela de estoque.
3. **Pedidos**: localizar o pedido; opcional **cancelar** e mostrar reserva voltando.
4. **Produtos e estoque**: **Entrada** em um produto abaixo do mínimo; mostrar coluna **Disponível** e **Livre**.

### 3.4 DBeaver / Workbench (se o professor pedir SQL)

Scripts na pasta `sql/`:

1. `TechPecas_schema.sql` — estrutura
2. `02_dml.sql` — carga inicial
3. `03_dql.sql` — consultas de gestão

Conexão igual ao app: `192.168.56.101:3306`, `aluno`, banco `techpecas`.

## 4. Conceitos que o professor pode perguntar

- **Estoque livre** = disponível − reservada. Pedido novo só **reserva**; cancelamento **devolve** reserva.
- **Ajuste de estoque** no app altera **disponível** (reposição ou baixa física), com limite na saída.
- **Cancelar pedido** não apaga linha: status **Cancelado**; faturamento no dashboard ignora cancelados.
- **Preço no item do pedido** é cópia do catálogo na hora da venda (RN18).
- Senhas de cliente: **hash SHA-256** no banco (não texto puro).

## 5. Arquivos importantes no GitHub

- `sql/` — DDL, DML, DQL
- `modelo/` — `.mwb` do Workbench
- `docs/` — memorial, DER, regras de negócio
- `streamlit_app.py`, `app_pages/`, `utils/banco.py` — aplicação
- `README.md` — como rodar o projeto

## 6. Problemas comuns

| Sintoma | Ação |
|---------|------|
| Connection refused na 3306 | VM ligada? MariaDB ativo? `bind-address = 0.0.0.0` na VM. |
| App não conecta | Conferir host **192.168.56.101**, não `127.0.0.1`, se o banco está na VM. |
| Erro ao cadastrar cliente | Preencher sem só autofill do navegador; sexo marcado. |
| Chrome pede tradução | Rodar `scripts\corrigir-idioma-streamlit.ps1` e reiniciar o Streamlit. |
| Menu da tabela em inglês | Normal do componente Streamlit; colunas e textos do app estão em português. |

## 7. Encerramento

Mostrar repositório **TechPecas-A3** no GitHub (commits, SQL, README, DER) e reforçar que cada integrante tem contribuição versionada no projeto.