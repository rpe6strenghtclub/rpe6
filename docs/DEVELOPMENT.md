# Desenvolvimento

## Tecnologias [Verificado no repo]

- Site, app e Meu treino: HTML, CSS e JavaScript puros, sem framework e sem build. App e Meu treino em arquivo único com CSS/JS inline.
- Hospedagem: GitHub Pages (branch `main`), domínio próprio por `CNAME`.
- Python 3: `scripts/gerar_comparativo.py` (Compare-se).
- Node.js: ferramentas opcionais em `tools/` (`preview.cjs`, `verify-files.cjs`, `verify.cjs`, `verify-behavior.cjs`, `verify-page.cjs`); as que capturam telas exigem Playwright e navegador.
- GitHub Actions: um workflow (`comparativo.yml`).
- Fora do repo: Google Apps Script (JavaScript V8), Cloudflare Workers (JavaScript, R2), OneSignal Web SDK v16.

## Estrutura do repositório

```
/                      site (index.html, styles.css, script.js, 404, robots, sitemap, CNAME)
assets/                imagens, vídeos, fontes, fotos de atletas
app/                   app da equipe (index.html gerado), manifest, ícones, workers de push
app/<beta>/            cópia de teste do app (nome ofuscado)
app/guias/             PDFs e imagens educativas
<meu-treino>/          página de treino pessoal (nome ofuscado)
<outras ocultas>/      pagamento da consultoria, redirecionamento do formulário
compare-se.html        comparativo
data/comparativo/      JSONs gerados mensalmente
scripts/               gerar_comparativo.py
tools/                 verificações opcionais do site
.github/workflows/     CI do comparativo
docs/                  esta documentação
```

Não existe `.gitignore`, `package.json`, testes automatizados do app nem validação de sintaxe do HTML gerado. [Verificado no repo]

## Fluxo de desenvolvimento do app

1. A fonte é um arquivo "master" do painel, **fora do repo**, com os dados e a lógica.
2. Um gerador Python (`gerar-app-site.py`, **fora do repo**) lê o master, remove/ajusta o manifest e os ícones, adiciona `noindex` e escreve `app/index.html`. O beta é gerado por um script equivalente local.
3. Mudanças são feitas no master, geradas para o **beta**, testadas e mostradas ao treinador. Só com "publica" o app real é regenerado e comitado em `main`.
4. Cache do GitHub Pages ~10 minutos: usar `?v=<número>` para furar ao testar o beta. O app tem um mecanismo próprio de recarga ao detectar nova versão.

Consequência: **não edite `app/index.html` nem o beta diretamente.** Sem o master, a edição seria sobrescrita ou divergiria. Migrar o master para o repo é decisão pendente (DECISIONS.md).

## Padrões

- Idioma da interface e dos textos: português do Brasil. Sem emojis; ícones só em SVG ou texto.
- Visual: fundo preto, texto branco, vermelho em ação, dourado apenas em nível/selo/pódio. Títulos Anton, texto Barlow.
- Toda página/tela nova tem botão "Voltar" visível.
- Seções do app são objetos em um array (`SEC`) com `id`; dados em variáveis JS no master.
- Estados do usuário no aparelho em `localStorage` (prefixo `rpe6…`).
- Commits: mensagens curtas descrevendo a mudança; PRs numerados (#NN) para o app de treino. [Verificado no histórico]
- Páginas internas usam `robots noindex`. Não listar páginas ocultas em `sitemap.xml`.
- Imagens: trocar arquivo = novo nome (cache); manter todas as variantes de `srcset`.

## Verificações locais (site)

```
node tools/preview.cjs        # servidor local em 127.0.0.1:4173 (PORT altera)
node tools/verify-files.cjs   # referências locais e imagens sem uso (só Node)
node tools/verify*.cjs        # demais: exigem Playwright e navegador
```
Não há equivalente para o app. Teste atual do app: abrir o beta em navegador/dispositivo real.

## Publicação

- Site e app: **só com autorização explícita do treinador** ("publica"). Push em `main` publica (GitHub Pages).
- Meu treino: pode publicar direto (acesso restrito ao treinador).
- Compare-se: automático (Action mensal comita dados).
- Apps Script e Worker: implantados à mão nas contas do treinador; o treinador autoriza permissões.
- Depois de publicar no app: perguntar sobre push (no máximo 1 por dia) e entregar texto de WhatsApp para a equipe.

## Fluxo para IAs

- ChatGPT (leitura via conector GitHub): entender requisito, especificar, revisar PR, pesquisar, rascunhar texto. Não executa código nem opera as contas.
- Claude: editar o app/site, executar no sandbox, operar Chrome, Apps Script e planilhas, abrir PR.
- Gabriel: aprova PR e dá o "publica".
- Antes de mexer: ler `docs/CONTEXT.md`. Ao mudar algo relevante: atualizar o doc no mesmo PR.
- Segurança: nunca colocar segredos, IDs de scripts/planilhas/formulários, URL `/exec`, dados de atletas ou financeiros neste repo.

## Branches

`main` recebe a publicação. Branches `claude/*` são de trabalho de IA. Proteção de `main` é informada pela auditoria, mas não foi conferida nas configurações nesta etapa.

## Não documentado / não verificado

- Procedimento exato de geração do beta (script local não está no repo).
- Conteúdo e estrutura interna do master do painel (não lido nesta etapa).
- Configurações de proteção de branch, exigência de PR e aprovações.
- Versão de Node/Python necessária; dependências de Playwright e navegador.
- Convenções de commit formais (só observadas no histórico).
- Procedimento de rollback (não há; sugere-se tags antes de mudanças grandes).
- Testes do Worker e dos Apps Script (inexistentes até onde se sabe).
