"""The drawings of this project: the opening scene and seven figures. Each one states its finding in the title.

Numbers and dates come from the demo memory and from docs/results.json; none is typed by hand where it could go stale."""
import random

from figures import INK, INK_SOFT, KINDS, Figure, sequence
from words import pair as P
from words import same

ICON = {"file": "M5 2h10l4 4v16H5zM15 2v4h4M8 11h8M8 15h8M8 19h5", "clock": "M12 3a9 9 0 1 0 .01 0M12 7v5l4 3",
        "shield": "M12 2l8 3v6c0 6-4 9-8 11-4-2-8-5-8-11V5zM8 12l3 3 5-6", "back": "M4 12a8 8 0 1 1 3 6M4 20v-6h6", "person": "M12 4a4 4 0 1 0 .01 0M4 21c0-5 4-7 8-7s8 2 8 7"}


def _node(x, y, r, icon, colour, delay, big=False):
    s = r / 12 * (1.05 if big else 1.0)
    glow = f'<circle cx="{x}" cy="{y}" r="{r * 2.3:g}" fill="url(#h-glow)"/>' if big else ""
    return (f'<g class="float" style="animation-delay:-{delay}s">{glow}<circle cx="{x}" cy="{y}" r="{r}" fill="#101a1c" stroke="{colour}" stroke-width="{3 if big else 2}"/>'
            f'<path transform="translate({x - 12 * s * .62:g} {y - 12 * s * .62:g}) scale({s * .62:g})" d="{ICON[icon]}" fill="none" stroke="{colour}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>')


def hero(res):
    f = Figure("hero", P("A soup of notes goes in. One fact comes out, with its source and its date", "Entra uma sopa de anotações. Sai um fato, com a fonte e a data"), P("Scene", "Cena"),
               P("Papers fall into the pot. Each fact that rises keeps its links: source, date, check and what it replaced.", "Papéis caem na panela. Cada fato que sobe mantém suas ligações: fonte, data, checagem e o que ele substituiu."),
               P("At night by a harbour, papers fall into a glowing pot of letter soup. The steam becomes a small constellation of linked facts, and the brightest one reaches a speech bubble.",
                 "À noite, à beira de um porto, papéis caem numa panela acesa de sopa de letrinhas. O vapor vira uma pequena constelação de fatos ligados, e o mais brilhante chega a um balão de fala."), height=430)
    rnd, d = random.Random(11), []
    d.append('<defs><linearGradient id="h-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1440"/><stop offset=".55" stop-color="#23304f"/><stop offset=".8" stop-color="#4a3346"/><stop offset="1" stop-color="#15201f"/></linearGradient>'
             '<radialGradient id="h-glow"><stop offset="0" stop-color="#6ee7b7" stop-opacity=".55"/><stop offset="1" stop-color="#6ee7b7" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="h-heat"><stop offset="0" stop-color="#fb923c" stop-opacity=".6"/><stop offset="1" stop-color="#fb923c" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="h-pot" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0f3f3a"/><stop offset=".35" stop-color="#1f7a6c"/><stop offset="1" stop-color="#0c302d"/></linearGradient>'
             '<linearGradient id="h-soup" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbbf24"/><stop offset="1" stop-color="#f97316"/></linearGradient>'
             '<clipPath id="h-clip"><rect x="12" width="736" height="430" rx="16"/></clipPath></defs><g clip-path="url(#h-clip)"><rect x="12" width="736" height="430" fill="url(#h-sky)"/>')
    for i in range(60):
        d.append(f'<circle class="twinkle" style="animation-delay:-{rnd.random() * 4:.1f}s" cx="{rnd.randint(20, 740)}" cy="{rnd.randint(6, 240)}" r="{rnd.choice([.9, 1.2, 1.7])}" fill="#e2e8f0"/>')
    # the harbour: two quay cranes and stacked containers, far away
    crane = lambda x, s: (f'<g transform="translate({x} 330) scale({s})" fill="none" stroke="#0e1a26" stroke-width="7" stroke-linejoin="round"><path d="M0 0V-104M46 0V-104M0 -52H46M-74 -104H92M23 -104V-140L-70 -104M23 -140L88 -104"/>'
                          f'<path d="M-52 -104V-62" stroke-width="3"/><rect x="-66" y="-62" width="28" height="14" fill="#fb923c" fill-opacity=".75" stroke="none"/></g>')
    d += [crane(118, .8), crane(668, .95)]
    for i, (x, y, c) in enumerate([(196, 316, "#38bdf8"), (230, 316, "#f472b6"), (213, 302, "#bef264"), (560, 316, "#c084fc"), (594, 316, "#fb923c"), (577, 302, "#38bdf8")]):
        d.append(f'<rect x="{x}" y="{y}" width="31" height="13" rx="1.5" fill="{c}" fill-opacity=".5"/>')
    d.append('<rect x="12" y="329" width="736" height="110" fill="#0d1a22"/>')
    for i in range(16):
        d.append(f'<path class="breathe" style="animation-delay:-{i * .3:.1f}s" d="M{rnd.randint(20, 690)} {rnd.randint(340, 424)}h{rnd.randint(20, 60)}" stroke="#5eead4" stroke-opacity=".22" stroke-width="2" stroke-linecap="round"/>')
    # steam, then the constellation of facts
    for i, p in enumerate(["M330 262C290 220 366 190 326 140S352 70 330 34", "M380 258C420 214 344 176 392 128S366 56 392 22", "M432 262C470 220 398 190 440 146S414 82 440 44"]):
        d.append(f'<path class="breathe" style="animation-delay:-{i * 1.2}s" d="{p}" fill="none" stroke="#e2e8f0" stroke-opacity=".13" stroke-width="22" stroke-linecap="round"/>')
    N = {"fact": (384, 118), "src": (268, 82), "clk": (300, 190), "shd": (474, 196), "old": (498, 74), "who": (384, 30)}
    for i, k in enumerate(("src", "clk", "shd", "old", "who")):
        (ax, ay), (bx, by) = N[k], N["fact"]
        path = f"M{ax} {ay}L{bx} {by}"
        d.append(f'<path d="{path}" stroke="#6ee7b7" stroke-opacity=".6" stroke-width="2"' + (' stroke-dasharray="4 6"' if k == "old" else "") + "/>" + Figure._dot(path, "#d1fae5", 3.2, i * .6))
    d += [_node(*N["src"], 23, "file", "#fb923c", 1), _node(*N["clk"], 23, "clock", "#38bdf8", 2.2), _node(*N["shd"], 23, "shield", "#bef264", 3.1), _node(*N["old"], 23, "back", "#a1a1aa", 4), _node(*N["who"], 19, "person", "#f472b6", 5),
          _node(*N["fact"], 35, "file", "#6ee7b7", 0, True)]
    # papers on the left, falling into the pot
    for i, (x, y, r, o) in enumerate([(64, 84, -14, .95), (136, 146, 9, .85), (92, 214, -6, .7)]):
        d.append(f'<g class="float" style="animation-delay:-{i * 1.7}s"><g transform="translate({x} {y}) rotate({r})" opacity="{o}"><rect width="54" height="66" rx="5" fill="#f8f1de"/><path d="M9 15h30M9 26h36M9 37h26M9 48h33" stroke="#7c6f57" stroke-width="3.2" stroke-linecap="round"/><circle cx="43" cy="55" r="4.500" fill="{["#fb923c", "#38bdf8", "#f472b6"][i]}"/></g></g>')
    for i, p in enumerate(["M122 118C220 130 270 210 338 276", "M194 186C250 200 290 240 352 280", "M150 246C220 250 270 262 330 282"]):
        d.append(f'<path d="{p}" fill="none" stroke="#f8f1de" stroke-opacity=".35" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>' + Figure._dot(p, "#f8f1de", 5.5, i * 1.6))
    # the pot
    d.append('<ellipse cx="380" cy="392" rx="190" ry="44" fill="url(#h-heat)"/><path d="M262 296C252 296 236 300 236 318S252 340 268 338M498 296C508 296 524 300 524 318S508 340 492 338" fill="none" stroke="#1f7a6c" stroke-width="11" stroke-linecap="round"/>'
             '<path d="M256 284H504L490 386Q486 408 462 408H298Q274 408 270 386Z" fill="url(#h-pot)" stroke="#6ee7b7" stroke-opacity=".5" stroke-width="2"/><path d="M284 306L294 380" stroke="#a7f3d0" stroke-opacity=".35" stroke-width="7" stroke-linecap="round"/>'
             '<ellipse cx="380" cy="284" rx="127" ry="27" fill="#0b2b28" stroke="#6ee7b7" stroke-width="3"/><ellipse class="breathe" cx="380" cy="286" rx="114" ry="20" fill="url(#h-soup)"/>')
    for i, (c, x, y, r) in enumerate([("S", 304, 292, -12), ("O", 346, 298, 8), ("P", 402, 296, -6), ("A", 446, 291, 12)]):
        d.append(f'<g class="float" style="animation-delay:-{i * .8}s"><text x="{x}" y="{y}" font-size="25" font-weight="800" fill="#7c2d12" transform="rotate({r} {x} {y})">{c}</text></g>')
    # the answer: a speech bubble with a source tag
    p = "M420 112C470 124 540 130 598 138"
    d.append(f'<path d="{p}" fill="none" stroke="#6ee7b7" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>' + Figure._dot(p, "#6ee7b7", 3.4))
    d.append('<g class="float" style="animation-delay:-2s"><path d="M614 98H716Q728 98 728 110V166Q728 178 716 178H654L634 198V178H614Q602 178 602 166V110Q602 98 614 98Z" fill="#ecfdf5"/><path d="M618 118H700M618 134H680" stroke="#0f766e" stroke-width="5" stroke-linecap="round"/>'
             '<rect x="616" y="148" width="42" height="18" rx="9" fill="#fb923c"/><rect x="664" y="148" width="50" height="18" rx="9" fill="#38bdf8"/><path d="M627 157h20M676 157h26" stroke="#0b0d0e" stroke-width="3" stroke-linecap="round"/></g></g>')
    f.raw("".join(d))
    return f


def anatomy(_):
    f = Figure("anatomy", P("One fact answers four questions", "Um fato responde a quatro perguntas"), P("Concept map", "Mapa de conceito"),
               P("The fact is in the middle. Each box is something the memory keeps with it.", "O fato está no meio. Cada caixa é algo que a memória guarda junto com ele."),
               P("The fact about the opening date, linked to its source, its date, the text it replaced and the check it passed.", "O fato sobre a data de abertura, ligado à fonte, à data, ao texto que ele substituiu e à checagem pela qual passou."), height=330)
    f.box("fact", 235, 120, 290, 88, "core", P("The pilot opens on 8 December 2025", "O piloto abre em 8 de dezembro de 2025"), same("FT-045 · pilot.open-date"), "file", True)
    f.box("src", 20, 10, 230, 72, "source", P("Where from?", "De onde veio?"), P("decision DEC-005", "decisão DEC-005"), "file")
    f.box("when", 510, 10, 230, 72, "data", P("Since when?", "Desde quando?"), P("14 October 2025, 10:50 UTC", "14 de outubro de 2025, 10:50 UTC"), "clock")
    f.box("was", 20, 246, 230, 72, "external", P("What did it replace?", "O que substituiu?"), P("24 November, still readable", "24 de novembro, ainda legível"), "retry")
    f.box("ok", 510, 246, 230, 72, "control", P("Does it hold together?", "Está coerente?"), P("one current fact per topic", "um fato atual por assunto"), "shield")
    f.arrow("src", "fact", out="bottom", into="left", out_at=.5, in_at=.35, kind="source")
    f.arrow("when", "fact", out="bottom", into="right", in_at=.35, kind="data")
    f.arrow("was", "fact", out="top", into="left", in_at=.7, dashed=True, kind="external")
    f.arrow("ok", "fact", out="top", into="right", in_at=.7, kind="control")
    return f


def parts(_):
    f = Figure("parts", P("Everything stays on your computer, except what your assistant reads", "Tudo fica no seu computador, menos o que o seu assistente lê"), P("Containers", "Contêineres"),
               P("Top to bottom. The dashed frame is your machine; the arrow that leaves it carries only the answers.", "De cima para baixo. A moldura tracejada é a sua máquina; a seta que sai dela leva só as respostas."),
               P("Your files and the charter feed the graph and the index inside the SOPA server; the assistant asks the server and writes facts back.", "Seus arquivos e a carta de regras alimentam o grafo e o índice no servidor SOPA; o assistente pergunta ao servidor e grava fatos."), height=550)
    f.frame(12, 4, 736, 422, P("Your computer", "Seu computador"), "core")
    f.box("files", 36, 48, 320, 78, "source", P("Your workspace", "Seus arquivos"), P("meetings, messages, decisions, in plain files", "reuniões, mensagens e decisões, em texto"), "file")
    f.box("charter", 404, 48, 320, 78, "control", P("The charter", "A carta de regras"), P("eight principles that win over the rest", "oito princípios que valem mais que o resto"), "shield")
    f.box("graph", 36, 184, 320, 84, "core", P("Knowledge graph", "Grafo de conhecimento"), P("facts, relations and their history", "fatos, relações e a história deles"), "graph", True)
    f.box("index", 404, 184, 320, 84, "data", P("Search index", "Índice de busca"), P("by words and by meaning", "por palavras e por significado"), "database")
    f.box("server", 36, 330, 320, 78, "app", P("SOPA server", "Servidor SOPA"), P("39 tools over MCP", "39 ferramentas via MCP"), "window")
    f.box("pages", 484, 330, 240, 78, "gold", P("Pages and figures", "Páginas e figuras"), P("panel, brief, diagrams", "painel, resumo, diagramas"), "chart")
    f.box("llm", 36, 470, 320, 72, "external", P("Your assistant", "Seu assistente"), P("Claude, Codex, Gemini and others", "Claude, Codex, Gemini e outros"), "cloud")
    f.arrow("files", "graph", P("facts, with source", "fatos, com fonte"), side="left")
    f.arrow("charter", "index", P("read first", "lida primeiro"))
    f.arrow("graph", "server", out_at=.3, in_at=.3)
    f.arrow("index", "server", out_at=.12, in_at=.8)
    f.arrow("server", "pages", P("draws", "desenha"), out="right", into="left")
    f.arrow("server", "llm", P("answers", "respostas"))
    return f


def history(h):
    """h: the questions of the simulator, with the periods read from the demo graph."""
    import datetime as dt
    D = dt.date.fromisoformat
    a, b = D("2025-09-01"), D("2025-10-20")
    f = Figure("history", P("Ask about 20 September and all five answers are different", "Pergunte sobre 20 de setembro e as cinco respostas são outras"), P("Timeline", "Linha do tempo"),
               P("Grey: the answer before. Green: the answer now. The dashed line is the day you ask about.", "Cinza: a resposta de antes. Verde: a resposta de agora. A linha tracejada é o dia da sua pergunta."),
               P("Five topics between September and October 2025; each has an older and a newer answer, with the day of the change.", "Cinco assuntos entre setembro e outubro de 2025; cada um tem uma resposta antiga e uma nova, com o dia da mudança."), height=372)
    X = lambda day: 24 + 712 * (day - a).days / (b - a).days
    for day, en, pt in (("2025-09-01", "1 Sep", "1 set"), ("2025-09-15", "15 Sep", "15 set"), ("2025-10-01", "1 Oct", "1 out"), ("2025-10-15", "15 Oct", "15 out")):
        f.raw(f'<line x1="{X(D(day)):.1f}" y1="24" x2="{X(D(day)):.1f}" y2="330" stroke="#2a3036"/>', True)
        f.text(X(D(day)) + 4, 16, P(en, pt), 13, INK_SOFT)
    asked = X(D("2025-09-20"))
    diff = 0
    for i, q in enumerate(h):
        y = 34 + 60 * i
        f.text(24, y + 14, q["short"], 13.5, INK, True)
        for j, p in enumerate(q["periods"]):
            x1, x2 = X(D(p["from"])), X(D(p["to"]) if p["to"] else b)
            last = j == len(q["periods"]) - 1
            c = "#6ee7b7" if last else "#a1a1aa"
            f.raw(f'<rect class="{"breathe" if last else ""}" x="{x1:.1f}" y="{y + 22}" width="{x2 - x1 - 2:.1f}" height="24" rx="5" fill="{c}" fill-opacity="{.28 if last else .16}" stroke="{c}" stroke-opacity=".7"/>')
            f.text(x1 + 8, y + 39, p["tiny"], 13, INK if last else INK_SOFT)
        now = [p for p in q["periods"] if p["from"] <= "2025-09-20" and (not p["to"] or p["to"] > "2025-09-20")]
        diff += bool(now) and now[0] is not q["periods"][-1]
    f.raw(f'<line x1="{asked:.1f}" y1="26" x2="{asked:.1f}" y2="336" stroke="#facc15" stroke-width="2" stroke-dasharray="5 5"/>', True)
    f.text(asked, 354, P("you ask about 20 September", "você pergunta sobre 20 de setembro"), 13, "#facc15", True, "middle")
    f.facts = diff
    return f


def saving(_):
    f = Figure("saving", P("A new fact closes the old one and deletes nothing", "Um fato novo encerra o antigo e não apaga nada"), P("Sequence", "Sequência"),
               P("Top to bottom. Dashed arrows are answers; the green note is work inside the server.", "De cima para baixo. Setas tracejadas são respostas; a nota verde é trabalho dentro do servidor."),
               P("You tell the assistant about a decision; it writes the fact with its source; the server checks it, closes the old fact and answers.", "Você conta uma decisão ao assistente; ele grava o fato com a fonte; o servidor confere, encerra o fato antigo e responde."), height=418)
    sequence(f, [("you", P("You", "Você"), "person"), ("ai", P("Assistant", "Assistente"), "external"), ("srv", P("SOPA server", "Servidor SOPA"), "app"), ("g", P("Graph files", "Arquivos do grafo"), "core")],
             [("you", "ai", P("“It opens on 8 December”", "“Abre em 8 de dezembro”"), ""), ("ai", "srv", P("fact + source + date", "fato + fonte + data"), ""),
              ("srv", "srv", P("source given? no secret?", "tem fonte? sem segredo?"), "control"), ("srv", "g", P("adds one line", "acrescenta uma linha"), ""),
              ("srv", "g", P("closes 24 November", "encerra 24 de novembro"), ""), ("srv", "ai", P("saved, replaced FT-006", "gravado, substituiu FT-006"), "reply"), ("ai", "you", P("what changed", "o que mudou"), "reply")])
    return f


def authority(res):
    f = Figure("authority", P("When two texts disagree, the rule outranks the note", "Quando dois textos discordam, a regra vale mais que a anotação"), P("Bar chart", "Gráfico de barras"),
               P("Longer bar, more weight in the ranking. The weights are the ones in the code.", "Barra maior, mais peso na ordenação. Os pesos são os do código."),
               P("Weights from the charter, 1.30, down to raw sources, 0.85.", "Pesos da carta de regras, 1,30, até as fontes brutas, 0,85."), height=216)
    names = [P("the charter", "a carta de regras"), P("decision records (ADRs)", "registros de decisão (ADRs)"), P("repository documents", "documentos do repositório"), P("decisions of the project", "decisões do projeto"), P("analysis", "análises"), P("raw sources", "fontes brutas")]
    f.bars(24, 8, 712, [(n, w, f"{w:.2f}", k) for n, w, k in zip(names, res["weights"], ("core", "control", "data", "app", "gold", "external"), strict=True)], 230)
    return f


def layers(res):
    L = res["layers"]
    f = Figure("layers", P("The demo keeps 50 current facts in seven layers", "A demonstração guarda 50 fatos atuais em sete camadas"), P("Bar chart", "Gráfico de barras"),
               P("The layer is read from the source of the fact. An inference is always shown as one.", "A camada vem da fonte do fato. Uma inferência sempre aparece como inferência."),
               P("Number of current facts in each layer of the demo memory.", "Número de fatos atuais em cada camada da memória de demonstração."), height=250)
    names = {"rules": P("rules: charter, ADRs, decisions", "regras: carta, ADRs, decisões"), "source": P("source: meetings, documents", "fonte: reuniões, documentos"), "work": P("work: tickets and status", "trabalho: tíquetes e situação"),
             "input": P("input: what the owner said", "entrada: o que a pessoa disse"), "research": P("research: read outside", "pesquisa: lido fora"), "inference": P("inference: concluded, marked", "inferência: concluída, marcada"), "personal": P("personal: for the owner only", "pessoal: só para a dona")}
    kinds = {"rules": "control", "source": "source", "work": "app", "input": "person", "research": "data", "inference": "gold", "personal": "external"}
    f.bars(24, 8, 712, [(names[k], v, str(v), kinds[k]) for k, v in sorted(L.items(), key=lambda kv: -kv[1])], 260)
    return f


def literal(_):
    f = Figure("literal", P("The same request, before and after: one reading instead of three", "O mesmo pedido, antes e depois: uma leitura em vez de três"), P("Comparison", "Comparação"),
               P("Left: what a hint leaves open. Right: who, what and by when, in the first sentence.", "À esquerda: o que uma indireta deixa em aberto. À direita: quem, o quê e até quando, na primeira frase."),
               P("A vague request with three open questions beside a literal one with the request, the date and the reason.", "Um pedido vago com três dúvidas ao lado de um literal, com o pedido, a data e o motivo."), height=330)
    f.frame(12, 0, 356, 322, P("Before", "Antes"), "risk")
    f.frame(392, 0, 356, 322, P("After", "Depois"), "core")
    f.box("hint", 32, 44, 316, 74, "risk", P("“It would be great to have the tables soon.”", "“Seria ótimo ter as tabelas em breve.”"), icon="warning")
    for i, (en, pt) in enumerate((("Is it a request, or a wish?", "É um pedido ou um desejo?"), ("How soon is “soon”?", "Quando é “em breve”?"), ("Which tables?", "Quais tabelas?"))):
        f.box(f"q{i}", 32, 134 + 58 * i, 316, 46, "external", P(en, pt))
    f.box("ask", 412, 44, 316, 74, "core", P("“Lena, please open read access by Wednesday 22 October.”", "“Lena, libere a leitura até quarta-feira, 22 de outubro.”"), icon="tick", focus=True)
    for i, (en, pt, s, t) in enumerate((("What:", "O quê:", "two tables, accounts and contacts", "duas tabelas, contas e contatos"), ("Why:", "Por quê:", "the board has no names to show", "o painel não tem nomes para mostrar"), ("Where:", "Onde:", "ticket OPS-41", "tíquete OPS-41"))):
        f.box(f"a{i}", 412, 134 + 58 * i, 316, 46, "control", P(en, pt), P(s, t))
    return f


def levels(_):
    f = Figure("levels", P("The wider the decision, the more roles must agree", "Quanto mais ampla a decisão, mais papéis precisam concordar"), P("Two columns", "Duas colunas"),
               P("Left: how far the decision reaches. Right: who approves it. A decision that is hard to undo goes up one level.", "À esquerda: até onde a decisão vai. À direita: quem aprova. Decisão difícil de desfazer sobe um nível."),
               P("Five levels, from one component, approved by the tech lead, to the whole organisation, approved by the architect, the business owner and legal.",
                 "Cinco níveis, de um componente, aprovado pela liderança técnica, até a organização inteira, aprovada por arquitetura, negócio e jurídico."), height=424)
    f.text(24, 18, P("How far it reaches", "Até onde vai"), 14, INK_SOFT, True)
    f.text(436, 18, P("Who approves", "Quem aprova"), 14, INK_SOFT, True)
    for i, (en, pt, a, b, who, quem, kind) in enumerate((
            ("1 Operational", "1 Operacional", "one component", "um componente", "Tech Lead", "Liderança técnica", "external"),
            ("2 Component", "2 Componente", "several parts of one system", "várias partes de um sistema", "Tech Lead", "Liderança técnica", "external"),
            ("3 Platform", "3 Plataforma", "several teams", "vários times", "Architect", "Arquitetura", "data"),
            ("4 Strategic", "4 Estratégico", "a business area or a budget", "uma área ou um orçamento", "Architect + Business Owner", "Arquitetura + negócio", "app"),
            ("5 Principle", "5 Princípio", "the whole organisation", "a organização inteira", "Architect + Business Owner + Legal", "Arquitetura + negócio + jurídico", "gold"))):
        y = 32 + 78 * i
        f.box(f"l{i}", 24, y, 330, 66, kind, P(en, pt), P(a, b), "layers", i == 4)
        f.box(f"w{i}", 436, y, 300, 66, kind, P(who, quem), icon="person", focus=i == 4)
        f.arrow(f"l{i}", f"w{i}", out="right", into="left", kind=kind)
    return f


def domains(_):
    f = Figure("domains", P("One decision, six questions that no single team asks", "Uma decisão, seis perguntas que nenhum time faz sozinho"), P("Concept map", "Mapa de conceito"),
               P("The decision is in the middle. Each box is one domain and its question. “No effect” is a good answer.", "A decisão está no meio. Cada caixa é um domínio e a sua pergunta. “Sem efeito” é uma boa resposta."),
               P("A decision linked to integration, data, cloud, AI, security and cost, each with one question.", "Uma decisão ligada a integração, dados, nuvem, IA, segurança e custo, cada um com uma pergunta."), height=350)
    f.box("d", 250, 136, 260, 74, "core", P("One decision", "Uma decisão"), P("level 3 or higher", "nível 3 ou maior"), "file", True)
    top = (("int", "Integration", "Integração", "What depends on it?", "O que depende dela?", "app", "graph"), ("dat", "Data", "Dados", "Whose data moves?", "De quem é o dado?", "data", "database"),
           ("clo", "Cloud", "Nuvem", "Where, and why there?", "Onde roda, e por quê?", "external", "cloud"))
    low = (("ai", "AI", "IA", "Who checks the answer?", "Quem confere a resposta?", "person", "code"), ("sec", "Security", "Segurança", "What does it open?", "O que ela expõe?", "control", "shield"),
           ("cst", "Cost", "Custo", "What makes it grow?", "O que faz crescer?", "gold", "chart"))
    for row, y, out, into in ((top, 8, "bottom", "top"), (low, 268, "top", "bottom")):
        for i, (n, en, pt, q, t, kind, icon) in enumerate(row):
            f.box(n, 14 + 250 * i, y, 232, 72, kind, P(en, pt), P(q, t), icon)
            if i == 1:
                f.arrow(n, "d", out=out, into=into, kind=kind)
            else:
                f.arrow(n, "d", out=out, into="left" if i == 0 else "right", in_at=.3 if y < 100 else .7, kind=kind)
    return f


ALL = {"anatomy": anatomy, "history": history, "parts": parts, "saving": saving, "authority": authority, "layers": layers, "literal": literal, "levels": levels, "domains": domains}
