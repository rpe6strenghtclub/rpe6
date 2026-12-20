# Arquitetura

Última verificação: 20/12/2026. Itens marcados [Verificado no repo] foram conferidos nos arquivos; [Auditoria] vem de relatório anterior e de contexto do treinador.

## 1. Visão geral

Tudo que o usuário final abre é **estático**, servido pelo GitHub Pages a partir da branch `main`. Não há servidor próprio nem build no repo. A parte dinâmica (dados do painel, reações, comentários, formulários, push, vídeos) está em serviços externos acessados direto do navegador.

## 2. Site público [Verificado no repo]

- Raiz: `index.html` (~300 KB, hub de seções e landing), `styles.css`, `script.js` (carrosséis e comportamento; ~8 KB), `404.html`, `favicon.ico`, `robots.txt`, `sitemap.xml`, `CNAME`.
- Sem framework e sem dependência de execução. Fontes via Google Fonts e arquivos locais em `assets/fonts/`.
- Medição e checkout: Google Tag Manager, Microsoft Clarity (o Analytics e o Search Console aparecem nas memórias do projeto), links de checkout da plataforma de pagamento e WhatsApp.
- Imagens em `assets/` (atletas, marca, eventos, fotos), incluindo vídeos MP4 curtos.
- `google…html` na raiz é verificação de propriedade do Search Console.
- O `README.md` descreve a **versão antiga do site** (landing da Academy) e está desatualizado em relação ao hub e ao app. A pasta `documentacao/` citada nele **não existe** mais.

## 3. App da equipe [Verificado no repo]

- Um único `app/index.html` (~895 KB) com HTML, CSS, JS e **dados embutidos** (variáveis JS como `ATHP`, `RESP`, `EVOL`, `EVENTS`, `DEST`, `CUSTOM`).
- PWA: `manifest.webmanifest` (start_url relativo, `standalone`, atalhos do ícone para Aquecimento, Perfil e Calendário), ícones, `apple-touch-icon`, e Service Worker de push da OneSignal (`OneSignalSDKWorker.js`, `OneSignalSDKUpdaterWorker.js`, que apenas importam o SDK).
- `noindex,nofollow`.
- **Portão de acesso**: tela de senha única da equipe. O código calcula SHA-256 de `"rpe6|" + senha normalizada` e compara com um hash fixo no HTML; o resultado fica em `localStorage`. **É uma barreira de interface, não criptografia**: os dados do painel estão em texto no próprio HTML, que é público. Ver "Segurança".
- Seções (ids no código `SEC`): ranking geral/masculino/feminino, melhores levantamentos por movimento, categoria de idade e de peso, hall da fama, perfil do atleta, strongman, recordes e destaques, calendário e resultados, ferramentas (calculadoras), selos, educativos (guias em PDF), PRs da equipe, mural/galeria/depoimentos, "Treinei hoje", planejador de tentativas, "Pergunte ao treinador".
- Estado local no aparelho: `localStorage` (≈40 usos; ex.: identidade "este sou eu", snapshots para as bolinhas de novidade).
- Guias em `app/guias/` (PDFs de regras, equipamentos, séries válidas do feeder, manual da planilha, RPE/PSE; imagens e cartazes de campeonatos).
- Atualização automática: o `<head>` contém `rpe6-build` e um `fetch` com cache-buster para recarregar quando há versão nova [Verificado no repo].

### Beta do app
Cópia do app em pasta de nome ofuscado dentro de `app/`, usada para validar mudanças antes de publicar no app real. Em 20/12/2026 o beta difere do app real em poucas linhas (diff de ~8 linhas ignorando o nome da pasta) [Verificado no repo].

## 4. Meu treino (treino pessoal do treinador) [Verificado no repo]

Página única (~175 KB) em pasta de nome ofuscado, `noindex,nofollow,noarchive`, com manifest e Service Worker de push próprios. Registra séries, descanso, PRs, e1RM, unidade kg/lb/placas, usa `localStorage` e `indexedDB`, e sincroniza com um web app do Apps Script. Acesso só pelo treinador. Pode publicar direto (exceção à regra de mockup).

## 5. Compare-se [Verificado no repo]

- `compare-se.html` lê `data/comparativo/{ipf,gpc,wrpf}[-faixa].json` via `fetch`.
- `scripts/gerar_comparativo.py` gera esses JSONs a partir do repositório do Open Powerlifting (clone esparso). Critério: só provas de 3 movimentos; IPF = Raw sem wraps (federação IPF e filiadas); GPC e WRPF = Raw com e sem wraps; cada atleta conta uma vez, com o melhor total na categoria; faixas etárias Sub-Júnior, Júnior, Master e M1 a M4 (idade = ano da prova menos ano de nascimento); mínimo de 5 atletas por categoria nas faixas.
- GitHub Action `comparativo.yml`: mensal (dia 2) e manual; gera e comita em `data/comparativo` com o usuário `rpe6-bot`. É o **único CI** do repo [Verificado no repo].

## 6. Páginas auxiliares [Verificado no repo]

- Página de pagamento da consultoria (`noindex,nofollow,noarchive`).
- Página de início que redireciona para um Google Form de entrada de alunos (`noindex`).

## 7. Integrações externas

| Serviço | Uso | Fonte |
|---|---|---|
| GitHub Pages | Hospedagem estática, domínio via `CNAME` | Repo |
| Google Apps Script (2 web apps) | Dados dinâmicos do app (reações, comentários, "Eu vou", formulários, fila, PIN de foto), push | Auditoria + referências no app |
| Google Forms/Sheets | Entrada de dados (cadastro, resultados, PR, evolução) e planilhas | Auditoria + links no app |
| OneSignal (plano Free) | Web push; SDK carregado do CDN da OneSignal | Repo (SDK) + auditoria |
| Cloudflare Worker + R2 | Vídeos e posts do app; autorização via token validado no Apps Script | Auditoria; app referencia o endereço |
| Open Powerlifting | Fonte de dados do Compare-se | Repo |
| Kiwify | Checkout da Academy | Repo (links) |
| GTM, Clarity, Analytics, Search Console | Medição e SEO do site | Repo (GTM, Clarity); memória (demais) |
| Instagram/YouTube | Links e vídeos embutidos (youtube-nocookie) | Repo |
| Metricool, Canva | Agendamento e artes (fora do código) | Auditoria |

## 8. Segurança (resumo)

1. Repo público contém o app inteiro, fotos de atletas, PDFs, links de formulários e endereços de web apps. [Verificado no repo]
2. Os dados do ranking e perfis estão em texto dentro de `app/index.html`; o portão de senha não os protege de quem lê o arquivo. [Verificado no repo] (a auditoria anterior supôs criptografia; só foi encontrado um `crypto.subtle.digest` SHA-256 para a senha)
3. Páginas "escondidas" dependem de endereço pouco óbvio (segurança por obscuridade); estão no repo público.
4. URLs de web apps do Apps Script são públicas por design; ações de escrita devem exigir token. Há ações de leitura/escrita sem token listadas como pendência.
5. Nenhuma chave de API foi encontrada na varredura do último commit (auditoria; não é prova absoluta). Segredos dos scripts ficam em Script Properties.

## Não documentado / não verificado

- Código atual dos dois Apps Script e do Worker (não está no repo; só cópias parciais fora dele).
- Esquema exato das abas das planilhas e dos formulários.
- Configuração do domínio/DNS, HTTPS e do Pages (painel do GitHub).
- Se o `sitemap.xml` e o `robots.txt` cobrem as páginas auxiliares (o sitemap lista só a raiz; as páginas ocultas têm `noindex`).
- Limites de uso (OneSignal Free, Cloudflare R2, cotas do Apps Script) não confirmados.
- Desempenho real (Lighthouse, Web Vitals) em produção.
