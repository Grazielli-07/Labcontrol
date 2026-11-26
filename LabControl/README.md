-- LabControl
Sistema acadêmico de empréstimo de equipamentos de laboratório.

-- Tecnologias
PostgreSQL/PLpgSQL, Python, Flask, Jinja, psycopg2, HTML e CSS.

-- Requisitos
PostgreSQL em execução e Python 3.10+.

-- Banco de dados
1. Conecte-se ao PostgreSQL e crie o banco:
   `CREATE DATABASE labcontrol;`
2. Conecte ao banco `labcontrol` pela extensão PostgreSQL do VS Code.
3. Execute todo o arquivo `database/01_banco_completo.sql`.
4. Execute `database/02_dados_teste.sql`.

-- Aplicação (PowerShell)
Na pasta do projeto:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:DB_NAME="labcontrol"
$env:DB_USER="postgres"
$env:DB_PASSWORD="postgres"
python app.py
```
Acesse http://127.0.0.1:5000

Se `py` não for reconhecido, instale Python e habilite sua inclusão no PATH.

-- Usuários de demonstração
admin@labcontrol.local, ana@aluno.local, bruno@aluno.local e carla@labcontrol.local.

-- Testes SQL
```sql
SELECT * FROM equipamentos_disponiveis();
CALL efetivar_emprestimo(2, CURRENT_DATE + 7,
 '[{"id_equipamento":1,"quantidade":2}]'::jsonb, 'Teste');
SELECT * FROM historico_usuario(2);
-- Use o ID do empréstimo criado:
CALL registrar_devolucao(1);
```

-- Observações
Projeto demonstrativo para avaliação acadêmica. Antes de uso real, implementar autenticação com hash de senha, autorização, proteção CSRF, validação adicional, configuração segura de SECRET_KEY e revisão de segurança.
