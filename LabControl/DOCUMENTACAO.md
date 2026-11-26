- Documentação das seis rotinas

-- 1. Trigger trg_descontar_estoque_item
Executada antes da inserção de um item. Para controle por quantidade, bloqueia a linha do equipamento, verifica o saldo e desconta a quantidade solicitada. Para controle individual, valida a quantidade de unidades disponíveis; a procedure associa os patrimônios.
Teste: efetive empréstimo de 2 unidades e confira `equipamentos.quantidade_disponivel`. Solicitação acima do saldo deve falhar.

-- 2. Trigger trg_historico_emprestimo
Executada após a criação do empréstimo ou alteração de status. Registra status anterior, novo status e data em `historico_emprestimos`.
Teste: crie e devolva um empréstimo; consulte a tabela pelo ID.

-- 3. Procedure efetivar_emprestimo
Recebe usuário, data prevista, itens em JSONB e observação. Verifica usuário ativo/desbloqueado, data, equipamentos e disponibilidade. Cria o empréstimo e itens. A trigger desconta o estoque por quantidade; para itens individuais, a procedure aloca patrimônios disponíveis.
Teste: `CALL efetivar_emprestimo(2,CURRENT_DATE+7,'[{"id_equipamento":1,"quantidade":2}]'::jsonb,'Teste');`

-- 4. Procedure registrar_devolucao
Recebe o ID do empréstimo ativo. Devolve quantidades ao saldo, libera patrimônios individuais e altera status/data de devolução. A trigger registra a alteração.
Teste: `CALL registrar_devolucao(ID);` Uma segunda chamada deve ser recusada.

-- 5. Function equipamentos_disponiveis
Retorna ID, nome, categoria, tipo de controle e saldo. Para controle individual, conta unidades com status DISPONIVEL.
Teste: `SELECT * FROM equipamentos_disponiveis();`

-- 6. Function historico_usuario
Recebe ID do usuário e retorna empréstimos, datas, status e resumo dos equipamentos.
Teste: `SELECT * FROM historico_usuario(2);`

-- Observação técnica
As operações da procedure são transacionais: se ocorrer exceção durante a chamada, as alterações da chamada são revertidas pelo PostgreSQL. O projeto é didático e requer revisão antes de uso institucional.
