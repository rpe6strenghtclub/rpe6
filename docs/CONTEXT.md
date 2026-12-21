# RPE6: contexto técnico (ponto de entrada)

Documento de entrada para IAs e pessoas que vão trabalhar nos projetos da RPE6 Strength Club. Leia este arquivo primeiro; os demais detalham cada tema.

> Este repositório é **público**. Os documentos descrevem a arquitetura de forma genérica. Não há (e não deve haver) credenciais, tokens, URLs privadas de Apps Script ou Worker, dados de atletas, valores financeiros ou código privado aqui. Ver "Regras para quem edita estes docs" abaixo.

## O que é a RPE6

RPE6 Strength Club é uma equipe de powerlifting e treinamento de força de São José dos Campos (SP), com acompanhamento online. O dono e treinador é Gabriel Duques. Os alunos recebem planilhas de treino no Google Planilhas; a equipe tem um painel (app web) e um site público.

## Mapa dos projetos

| Projeto | O que é | Onde vive | Neste repo? |
|---|---|---|---|
| Site público | Landing e hub de seções (HTML/CSS/JS estático) | Raiz do repo, GitHub Pages, domínio próprio via `CNAME` | Sim |
| App da equipe | Painel web (PWA) protegido por senha única da equipe | `app/index.html` (arquivo único gerado) | Só o arquivo gerado |
| Beta do app | Cópia do app para testar antes de publicar | Pasta de nome ofuscado dentro de `app/` | Sim |
| Meu treino | Página de treino pessoal do treinador (acesso restrito por endereço não divulgado) | Pasta de nome ofuscado na raiz | Sim |
| Compare-se | Comparativo de marcas com dados do Open Powerlifting | `compare-se.html` + `data/comparativo/*.json` | Sim |
| Páginas auxiliares | Pagamento da consultoria e redirecionamento do formulário de início | Pastas de nome ofuscado, `noindex` | Sim |
| Apps Script (2 projetos) | Backend do app: reações, comentários, "Eu vou", formulários, push, PIN | Conta Google do treinador | **Não** |
| Worker Cloudflare | Upload e entrega de vídeos/posts do app (R2) | Conta Cloudflare | **Não** |
| Planilhas de alunos, TEMPLATE, resultados | Dados e treinos | Google Drive | **Não** (e não devem entrar) |
| Biblioteca central de planilhas | Apps Script compartilhado (menu RPE6: Nova semana, Proteger) | Google | **Não** |

## Como as peças se conectam (resumo)

```
Atletas/alunos ──> Google Forms ──> Planilha de resultados ──> Apps Script ──> app (JSON via web app)
                                          │                         │
                                          └─> CSV/aba pública       └─> OneSignal (push web)
Navegador ──> GitHub Pages (site + app estáticos)
App ──> Worker Cloudflare (vídeos/posts)  [token validado no Apps Script]
GitHub Action mensal ──> Open Powerlifting ──> data/comparativo/*.json ──> Compare-se
```

Detalhes em [ARCHITECTURE.md](ARCHITECTURE.md).

## Fonte da verdade (importante)

- O arquivo `app/index.html` é **gerado**. A fonte é um arquivo "master" do painel que **não está neste repo**, mais um script gerador em Python (também fora). Editar `app/index.html` direto é um desvio do fluxo e será sobrescrito na próxima geração. Detalhes e limites em [DEVELOPMENT.md](DEVELOPMENT.md).
- O código do Apps Script e do Worker vive fora do GitHub. Este repo não tem cópia atualizada deles.
- As regras de negócio e de planilha hoje também estão em memória/skills do Claude e arquivos do projeto do treinador, fora do repo. Os docs aqui consolidam o que foi possível confirmar.

## Regras de trabalho do treinador (para qualquer IA)

1. **Nunca publicar direto** no site `rpe6.com.br` ou no app da equipe. Fazer no mockup/beta, o Gabriel confirma, só então publica ("publica"). Exceção: a página de treino pessoal (acesso só dele).
2. Respostas em português do Brasil, curtas, tom profissional, sem emojis (nem como ícones no app/site; usar texto ou SVG), terminologia correta de powerlifting.
3. Paleta do app e site: preto, vermelho e branco. Dourado só em nível, selo e pódio.
4. Toda tela nova de app/site tem botão "Voltar".
5. Credenciais nunca em chat, memória ou repo. Apps Script: quem autoriza permissões do Google é o treinador, nunca a IA.
6. Máximo de 1 push de aviso de atualização do app por dia.

## Índice dos documentos

| Arquivo | Conteúdo |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Site, app, beta, integrações, dados, segurança |
| [BUSINESS_RULES.md](BUSINESS_RULES.md) | Regras de negócio, planilha de treino, resultados, ranking |
| [GOOGLE_APPS_SCRIPT.md](GOOGLE_APPS_SCRIPT.md) | Projetos Apps Script, funções, integrações, segredos |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Tecnologias, estrutura, padrões, processo e publicação |
| [DECISIONS.md](DECISIONS.md) | Decisões técnicas e pendências conhecidas |

## Convenções de confiança usadas nos docs

- **[Verificado no repo]**: conferido nos arquivos deste repositório em 20/12/2026.
- **[Auditoria]**: vem da auditoria de 20/12/2026 e do material de contexto do treinador; **não** foi possível reconferir no repo ou no ambiente de origem.
- **[Não verificado]**: informação sem confirmação. Cada documento termina com a seção "Não documentado / não verificado".

## Regras para quem edita estes docs

- Quem muda algo relevante atualiza o doc no mesmo PR.
- Não escrever: senhas, hashes, tokens, IDs de scripts/planilhas/formulários, URLs `/exec`, URL do Worker, e-mails, telefones, nomes de atletas ou alunos, valores financeiros, nomes das pastas ofuscadas.
- Não inventar. Se não souber, registrar em "Não documentado / não verificado".

## Não documentado / não verificado

- Estado ao vivo dos Apps Script, do Worker e das planilhas (sem acesso nesta etapa).
- Histórico git completo (varredura de segredos feita só no último commit pela auditoria).
- Configurações do GitHub (proteção de branch, secret scanning) e do GitHub Pages.
- Limites reais do ChatGPT Go e se o conector GitHub enxerga repositórios privados.
