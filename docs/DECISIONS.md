# Decisões técnicas e pendências

Formato: data, decisão, motivo. Origem: memórias e contexto do treinador; auditoria de 20/12/2026. Não reconferido em ambiente vivo.

## Decisões

| Data | Decisão | Motivo |
|---|---|---|
| 06/12/2026 | Painel da equipe, não página de semana do aluno | Aluno não conseguiria atualizar nada; foco no painel |
| 06/12/2026 | Resultados registrados pelos próprios atletas via formulário; sem importar histórico antigo | Controle e simplicidade |
| 06/12/2026 | Ranking por Dots, categorias de 10 em 10 kg, amadores e federados separados | Equipe tem atletas de federações diferentes e muitos só amadores |
| 10/12/2026 | Apps Script: a IA cola e configura, o treinador faz só a autorização | Segurança e conforto |
| 11/12/2026 | Site e app: sempre mockup/beta primeiro; publicar só com "publica" | Evitar mudanças não revisadas em produção |
| 11/12/2026 | PRs ao vivo por aba publicada da planilha de resultados | Atualização sem varredura constante das planilhas de alunos |
| 11/12/2026 | Push por OneSignal Free (web push); chave só em Script Properties | Custo zero |
| 12/12/2026 | Reações/comentários em Apps Script separado do de push | Isolamento e manutenção |
| 12/12/2026 | Central de notificações em planilha (caixa marca o envio) | Evita página de aprovação com login Google |
| 03/12/2026 | Biblioteca central única de Apps Script para as 41 planilhas de alunos | Corrigir em um lugar só |
| 14/12/2026 | Cloudflare só no plano gratuito | Custo |
| 15/12/2026 | Sem emojis; botão Voltar em toda tela nova | Padrão de interface |
| 15/12/2026 | Meu treino pode publicar direto | Só o treinador usa |
| 16/12/2026 | No máximo 1 push de atualização por dia | Evitar cansaço da equipe |
| 20/12/2026 | Arquitetura multi-IA: repo como fonte única, docs em Markdown modular, ChatGPT lê via conector GitHub, Claude executa; sem RAG nem MCP próprio | Simplicidade e economia |
| 20/12/2026 | Etapa 1: só documentar; não migrar código | Primeiro contexto confiável e seguro |

## Pendências técnicas

### Segurança e governança
1. **Visibilidade do repositório (decisão do treinador).** Público hoje, com o app inteiro. GitHub Pages em repo privado exige plano pago; alternativa: repo público só para o site e repo privado para app/docs/código.
2. **Dados do painel em texto no HTML público do app**; o portão de senha é só interface. Avaliar: dados servidos após autenticação (senha da equipe com dados criptografados, link por pessoa ou Cloudflare Access). Já agendado para quando o app de treino entrar no app da equipe.
3. Páginas ocultas por obscuridade (beta, Meu treino, pagamento, formulário) em repo público.
4. Web apps do Apps Script: ações `ts`/`us` sem token; exigir token em toda escrita.
5. Histórico git não varrido por segredos; ativar secret scanning e push protection.
6. Exigir PR e aprovação para `main` (sem push direto de IA); criar tags antes de mudanças grandes.

### Código e versionamento
7. Master do painel e `gerar-app-site.py` fora do repo; levar para o repo (após decidir a visibilidade).
8. Código do Apps Script e do Worker fora do repo; plano: `clasp pull` manual dos dois projetos.
9. README do repo desatualizado e referência a `documentacao/` inexistente.
10. Sem CI de validação do app (sintaxe do HTML/JS), sem `.gitignore`, sem template de PR com checklist de docs.

### Produto (do treinador)
11. Times do app (divisão e premiações por time) adiados para 21/12/2026.
12. Revisar a área educativa (Guias) e pedir mais conteúdo dos PDFs.
13. Rankings de eventos amadores no site: pausado; lembrar toda segunda 9h.
14. App de treino pessoal: dividir "inferiores" em quadríceps, glúteo, adutores e posteriores; marcar agonistas e sinergistas; exercício com mais de um músculo vai em "compostos", de um só em "isolados".
15. Dedup de PR duplicado no feed; exclusão de PR não apaga linha da planilha; retomada de upload de vídeo.
16. Federados com link por seção; retrospectiva; campeonato ao vivo.

### Plano da arquitetura multi-IA (etapas)
1. Docs modulares (esta etapa). 2. Decidir visibilidade do repo. 3. Levar master, gerador, worker e `.gs` ao repo. 4. `clasp pull` manual. 5. Teste real: ChatGPT gera uma spec e compara com o que o Claude faria. 6. Template de PR e secret scanning. 7. Revisão cruzada. 8. CI simples.

## Como registrar uma nova decisão

Adicionar linha na tabela com data, decisão e motivo, no mesmo PR da mudança. Não incluir segredos, IDs ou dados pessoais.

## Não documentado / não verificado

- Decisões anteriores a dezembro/2026 (histórico de migração de alunos está em arquivos fora do repo).
- Estado real do GitHub (proteções, Pages, secret scanning) e do Cloudflare/OneSignal.
- Se alguma pendência acima já foi resolvida depois das memórias usadas.
- Custos e limites reais dos planos Claude e ChatGPT Go.
- Critério objetivo de "pronto" para migrar código ao repo.
