# Regras de negócio e funcionamento da RPE6

Origem: arquivos do projeto do treinador e memórias do Claude (nov a dez/2026), conferidos quando possível no repo. Itens marcados [Repo] foram vistos no código; os demais são [Auditoria]/[Contexto do treinador] e não podem ser reconferidos aqui.

## 1. Operação da equipe

- Equipe de powerlifting e treino de força com foco em atletas competidores e não competidores; a maioria dos alunos treina força. O treinador também atende hipertrofia, organiza, administra e arbitra campeonatos de powerlifting.
- Alunos recebem planilha individual no Google Planilhas; o treinador monta e atualiza semanalmente. Atletas e outros treinadores da equipe registram resultados em formulários.
- Nem todos os integrantes da equipe são alunos do treinador; há outros treinadores na lista de cadastro.
- Campeonatos: inscrições por Google Forms e classificação no dia da prova em Google Planilhas.
- A Academy (plataforma de cursos) tem planos com checkout externo; independente da equipe. Valores não são documentados aqui. [Repo: links de checkout no site]

## 2. Planilha de treino do aluno

### Estrutura (TEMPLATE)
Abas principais: uma aba por semana (nome = data da segunda-feira, `dd/mm/aa`), AQUECIMENTO, MARCAS, PLANEJAMENTO, DADOS COMPARATIVOS, EXERCICÍOS (lista de exercícios para validação), OPL DADOS e FED DADOS (dados de referência, ocultas), MODELO SEMANA (oculta, base para novas semanas). Há uma coluna "REPS FEITAS" no template (14/12/2026).

### Cabeçalho da aba de semana
Nome, categoria de peso, marcas S/B/D (agachamento, supino, terra), total, IPF GL, OHP, dúvida urgente, séries na semana, macrociclo/bloco/semana, competição e data (com contagem de semanas restantes e fase), data da semana, sexo (T2), logo. Contato de emergência vem no modelo.

### Regras estabelecidas
- O treinador digita S/B/D (e OHP se houver) **só no cabeçalho da semana nova**; a aba MARCAS lê o cabeçalho da aba nomeada na coluna A por fórmula (INDIRECT). Semanas antigas ficam congeladas em valores.
- MARCAS!A guarda o nome da aba como **texto**; ao renomear uma aba é preciso digitar o mesmo nome na MARCAS.
- TOTAL, CATEGORIA e IPF GL precisam de fórmulas até a linha 221; a coluna J (fonte da categoria) fica oculta e **não deve ser apagada**.
- Exercício principal do dia (agachamento, supino, terra e variações) ocupa **3 linhas**; acessórios, 1 linha.
- O aluno edita só REPS, CARGA, RPE FEITO, OBS ALUNO e as calculadoras/áreas amarelas indicadas. O resto é protegido; só o treinador edita.
- Competição e data ficam na PLANEJAMENTO; as semanas puxam de lá.
- Nomes de exercício devem coincidir exatamente com a lista da aba EXERCICÍOS.
- Arredondamento de carga em 2,5 kg.
- Migração do layout antigo para o novo: semanas visíveis recebem o layout novo; antigas ficam ocultas e congeladas em valores; backup antes. Correção feita em um aluno vale também para o TEMPLATE e os demais, salvo pedido "só neste aluno".
- Em 03/12/2026 as 41 planilhas de alunos passaram a usar uma biblioteca central de Apps Script (menu RPE6: Nova semana, Proteger todas as abas, evento de edição). A primeira execução em cada planilha exige autorização do treinador.

### Regra de decisão do treinador
Qualquer IA só altera planilha de aluno mediante pedido do treinador. Scripts e replicações em lote: planejar e pedir autorização antes.

## 3. Resultados de competição e ranking da equipe

- Atletas registram resultados em um **formulário de cadastro** (uma vez por atleta: nome, sexo, categoria de peso, RMs, treinador, nascimento, Instagram) e um **formulário de competição** (por campeonato). Quem não registra, não entra no ranking.
- **Amadores e federados são separados** em ranking e médias. Federações aceitas: IPF, GPC, WRPF, Conbrafa (Jogos Abertos do Interior) e Outra. Para federados importa a federação homologada, não o estado.
- **Ranking geral por Dots**; categorias de peso de 10 em 10 kg (limite da categoria; "+120" usa 130). Total só conta em "Powerlifting completo"; supino/terra isolados contam como single lift.
- Nomes padronizados pelo nome mais completo do cadastro; dúvida sobre homônimo: perguntar ao treinador.
- Painel do app deriva disso: rankings, melhores marcas, por categoria de peso/idade, hall da fama, perfil do atleta, médias da equipe, selos, desafio coletivo (+25 kg no total da equipe).
- Quem faz PR registra num formulário próprio (movimento, carga, **repetições**, data, campeonato opcional, link de vídeo); alimenta a lista "PRs da equipe" com reações e comentários. Respostas antigas sem repetições são tratadas como 1RM.
- Todo depoimento no app usa o texto exato da pessoa (só ortografia corrigida; palavrões omitidos se o treinador pedir). Há três autorizações obrigatórias no formulário de evolução (uso de dados no painel, nome e depoimento, imagem).
- Treino dos alunos (e1RM da aba MARCAS) entrar no painel é versão futura.

## 4. Comparativo (Compare-se)

Mesmo critério do script de geração (ver ARCHITECTURE.md): provas de 3 movimentos, Raw (e wraps conforme federação), melhor total por atleta, mínimo de 5 atletas por categoria nas faixas etárias. [Repo]

## 5. Comunicação e marca

- Voz do treinador: direta, sem marketing agressivo, sem frases genéricas de IA, sem emojis.
- Visual: preto, vermelho e branco; dourado só em nível/selo/pódio; Anton (títulos) e Barlow (texto); texto enxuto.
- Notificações push: máximo 1 por dia com avisos de atualização do app; agrupar atualizações.
- Posts e artes: Metricool (agendamento) e Canva; carrosséis seguem padrão visual próprio. Detalhes vivem em skills do Claude, fora do repo.

## Não documentado / não verificado

- Fórmulas exatas da planilha (só as regras descritas; o conteúdo vivo das planilhas não foi aberto).
- Cálculo de Dots/IPF GL implementado (fórmulas e coeficientes) no app e nas planilhas.
- Regras de nível e selos do app (critérios e faixas) e do desafio de equipe.
- Regras comerciais da consultoria e da Academy (preços, prazos, condições).
- Regulamento dos campeonatos organizados pelo treinador (inscrição, categorias, desempates).
- Processo de arbitragem e de classificação no dia da prova (planilha de campeonato não revisada nesta etapa).
- Planejamento periodizado (macrociclo/bloco) como método: apenas os campos existem; a metodologia não foi documentada.
