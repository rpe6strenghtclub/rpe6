# Google Apps Script

Estado: **código fora deste repositório**. Esta descrição vem da auditoria de 20/12/2026, de cópias parciais `.gs` e de memórias do projeto. Nada aqui foi reconferido nos projetos vivos.

Por segurança (repo público), **não há IDs de scripts, planilhas ou formulários, nem URLs `/exec`**. Para obtê-los, falar com o treinador.

## Projetos

### 1. Script "antigo" (vinculado à planilha de resultados)
- Lista de nomes: atualiza a pergunta de nome do formulário de competição a partir da aba de atletas (gatilho ao enviar formulário de cadastro e gatilho semanal; não altera a lista se o cadastro estiver vazio).
- Push: funções de lembrete (diário às 20h exceto domingo; resumo no domingo) e de aviso de PR novo (gatilho a cada 5 min lendo respostas do formulário de PR e enfileirando na aba "Central de notificações").
- Central de notificações: linha com título e mensagem; ao marcar a caixa, chama a API da OneSignal e envia push à equipe.
- Criação/ajuste de formulários (ex.: evolução; campos opcionais; autorizações obrigatórias; repetições no PR) e menu `onOpen`.
- Lê o web app do projeto 2 para saber os dias de treino ("Treinei hoje").

### 2. Script "novo" (projeto separado, web app público)
- Executa como o treinador; acesso "qualquer pessoa" (necessário para o app chamar).
- Ações observadas pelo nome do parâmetro `a`: listar PRs recentes (`p`), reações (`r`, contagens por ids), comentários (`c`), "Eu vou" no calendário (`v`/`vs`), dias de treino (`ts`/`us`), foto de perfil com PIN (função com hash HMAC e bloqueio por tentativas), fila de posts/notificações (segredo `NQ_SECRET`), validação de token de usuário para o Worker.
- Dados guardados em Script Properties (chaves por PR/evento/atleta).
- Leitura da aba pública de PRs da planilha de resultados via SpreadsheetApp.

### 3. Biblioteca central das planilhas de alunos
- "RPE6 - BIBLIOTECA CENTRAL" (identificador `RPE6`, modo HEAD). Cada planilha de aluno tem um wrapper de poucas linhas (`onOpen`, `novaSemana`, `protegerPlanilha`, `onEdit`).
- Funções: Nova semana (copia a aba mais recente, nomeia com a data +7, protege, cria linha na MARCAS), Proteger todas as abas, contadores de bloco/semana.
- Nova semana é restrita ao treinador. A primeira execução exige "Revisar permissões" feita **só por ele**.
- Para um aluno novo, o wrapper é instalado ao final da migração.

### 4. Script de migração (uso interno do treinador)
- Função `rodar` lê um JSON de migração de uma pasta de backups no Drive e monta a planilha a partir do TEMPLATE; gera relatório de conferência. Uso e passos estão nos arquivos de contexto do treinador, fora do repo.

### 5. Script do TEMPLATE e outros
- Cópias de apoio usadas na migração. Não detalhadas.

## Segredos e permissões

- Segredos ficam em **Script Properties** (chave da OneSignal e ID do app, segredo de token, segredo da fila). Nunca no código, no chat, na memória ou no repo.
- Autorização OAuth dos scripts: só o treinador clica em "Revisar permissões".
- Regra do treinador (10/12/2026): ao criar Apps Script, a IA cola o código, configura e deixa só a autorização final para ele.

## Integrações

| De | Para | Como |
|---|---|---|
| App | Script 2 | `fetch` ao web app (GET com `a=...`) |
| Script 1 e 2 | OneSignal | API REST (chave em Script Properties) |
| Script 2 | Planilha de resultados | SpreadsheetApp |
| Worker Cloudflare | Script 2 | Validação de token do usuário antes de upload/lista/edição |
| Formulários | Script 1 | Gatilhos de envio |
| Planilhas de alunos | Biblioteca | Biblioteca Apps Script |

## Riscos conhecidos

- Algumas ações do web app (`ts`/`us`) funcionam sem token (pendência registrada pela própria equipe).
- URLs `/exec` aparecem no app público (por design); qualquer pessoa que as obtiver pode chamá-las. Toda escrita deve validar token.
- Código só no editor do Google: sem versionamento, sem teste, sem revisão. O plano é espelhar com `clasp pull` manual (ver DECISIONS.md).

## Não documentado / não verificado

- Código vivo atual dos projetos 1 e 2 e suas versões implantadas (as cópias em `/mnt/project-files` são parciais).
- Lista completa de ações e de parâmetros do web app, formatos de resposta e códigos de erro.
- Cotas, limites de execução e quantidade real de gatilhos.
- Código da biblioteca central e do script de migração (descritos por memória; não relidos).
- Quais scripts ainda não migraram para a biblioteca (aluno novo e planilhas fora do lote de 41).
- Histórico e proprietários das contas.
