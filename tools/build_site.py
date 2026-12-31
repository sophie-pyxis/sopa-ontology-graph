#!/usr/bin/env python3
"""Builds the public page and its figures, in English and in Portuguese.

    python3 tools/build_site.py             writes docs/index.html, docs/pt/index.html, docs/img/ and docs/img/pt/
    python3 tools/build_site.py --measure   measures docs/results.json again first
    python3 tools/build_site.py --check     fails when a file on disk differs from what this script builds

Python 3.12 or newer, standard library only. The figure engine (figures.py), the style and the script are shared with the
author's other repositories. The numbers come from docs/results.json and from the demo memory."""
import json
import re
import subprocess
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "server")]
import scenes  # noqa: E402
import words  # noqa: E402
from plate import key_text, page_style, without_font  # noqa: E402
from words import pair as P  # noqa: E402

REPO = "https://github.com/sophie-pyxis/sopa-ontology-graph"
SITE = "https://sophie-pyxis.github.io/sopa-ontology-graph/"
GRAPH = ROOT / "demo/workspace/_graph"


def rows(name):
    return [json.loads(x) for x in (GRAPH / name).read_text(encoding="utf-8").splitlines() if x.strip()]


def measure():
    """Every number of the page, counted or timed here."""
    import graph as G
    kb = (ROOT / "server/kb.py").read_text(encoding="utf-8")
    test = subprocess.run([sys.executable, "-B", str(ROOT / "server/selftest.py")], capture_output=True, text=True).stdout
    decision = subprocess.run([sys.executable, "-B", str(ROOT / "skills/corporate-architect-practice/scripts/decision_check.py"), "--selftest"], capture_output=True, text=True).stdout
    n, of, secs = re.search(r"(\d+) of (\d+) in ([\d.]+) s", test).groups()
    import diagram_catalog
    g = G.Graph(GRAPH)
    rep, b = g.check(), g.bench()
    return {"tools": len(re.findall(r"@mcp\.tool\(\)", kb)), "visuals": len(diagram_catalog.CATALOG), "skills": len(list((ROOT / "skills").glob("*/SKILL.md"))),
            "decision_tests": [int(x) for x in re.search(r"(\d+) of (\d+)", decision).groups()], "tests": [int(n), int(of)], "test_seconds": float(secs), "facts": len(g.facts), "facts_current": sum(g.layers()["facts"].values()), "relations": len(g.live_edges()),
            "layers": g.layers()["facts"], "errors": len(rep["errors"]), "questions": [sum(c["ok"] for c in rep["competency"]), len(rep["competency"])],
            "search_ms": b["p50_ms"], "searches": b["searches"], "weights": [G.TIER_WEIGHT[i] for i in range(1, 7)]}


# ---------------------------------------------------------------- the questions of the simulator, checked against the demo memory
def questions():
    F, E = rows("facts.jsonl"), rows("edges.jsonl")

    def facts(key, texts):
        fs = sorted((f for f in F if f["key"] == key), key=lambda f: f["as_of"])
        assert len(fs) == len(texts), key
        return [{"from": f["as_of"], "to": f.get("valid_to"), "src": f["refs"][0], "id": f["id"], "tiny": a, "text": t} for f, (a, t) in zip(fs, texts, strict=True)]
    build = sorted((e for e in E if e["to"] == "Customs Gateway" and e["relationType"] == "builds"), key=lambda e: e["valid_from"])
    assert [e["from"] for e in build] == ["Owen Baptiste", "Mei Tanaka"]
    who = [{"from": e["valid_from"], "to": e.get("valid_to"), "src": e["source"], "id": "", "tiny": P(e["from"], e["from"]), "text": P(t, p)} for e, (t, p) in zip(build, (
        ("Owen Baptiste builds Customs Gateway.", "Owen Baptiste constrói o Customs Gateway."), ("Mei Tanaka builds Customs Gateway.", "Mei Tanaka constrói o Customs Gateway.")), strict=True)]
    return [
        {"q": P("When does the pilot open?", "Quando o piloto abre?"), "short": P("Opening date", "Data de abertura"), "periods": facts("pilot.open-date", [
            (P("24 November", "24 de novembro"), P("The pilot opens on 24 November 2025.", "O piloto abre em 24 de novembro de 2025.")), (P("8 Dec", "8 dez"), P("The pilot opens on 8 December 2025.", "O piloto abre em 8 de dezembro de 2025."))])},
        {"q": P("Who builds Customs Gateway?", "Quem constrói o Customs Gateway?"), "short": P("Builder of Customs Gateway", "Quem constrói o Customs Gateway"), "periods": who},
        {"q": P("How do the temperature readings arrive?", "Como chegam as leituras de temperatura?"), "short": P("Temperature readings", "Leituras de temperatura"), "periods": facts("source.reefer.feed", [
            (P("a continuous stream", "fluxo contínuo"), P("As a continuous stream.", "Em fluxo contínuo.")), (P("15-minute files", "arquivos de 15 min"), P("As files, every 15 minutes.", "Em arquivos, a cada 15 minutos."))])},
        {"q": P("How many shippers are in the first group?", "Quantos clientes entram no primeiro grupo?"), "short": P("First group", "Primeiro grupo"), "periods": facts("pilot.group", [
            (P("twelve shippers", "doze clientes"), P("Twelve shippers.", "Doze clientes.")), (P("eight shippers", "oito clientes"), P("Eight shippers, each with cargo in at least two products.", "Oito clientes, cada um com carga em pelo menos dois produtos."))])},
        {"q": P("Which time zone do the berth times use?", "Que fuso têm os horários de atracação?"), "short": P("Berth times", "Horários de atracação"), "periods": facts("source.berth.time", [
            (P("no time zone", "sem fuso"), P("The file does not say which time zone.", "O arquivo não diz qual é o fuso.")), (P("UTC + port offset", "UTC + diferença do porto"), P("They were quay local time. They are stored in UTC, with the port's offset beside them.", "Eram horário local do cais. São guardados em UTC, com a diferença do porto ao lado."))])}]


# ---------------------------------------------------------------- the page
def T(s):
    return escape(words.say(s), quote=True)


def link(url, text):
    return f'<a href="{escape(url, quote=True)}">{T(text)}</a>'


def table(caption, head, body):
    return (f'<div class="scroll" tabindex="0" role="group" aria-label="{T(caption)}"><table><caption>{T(caption)}</caption><thead><tr>' + "".join(f'<th scope="col">{T(c)}</th>' for c in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c if c.startswith('<') else T(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")


def results(R):
    sec = f"{R['test_seconds']:.1f} s"
    return [(P("Tools that answer over MCP", "Ferramentas que respondem via MCP"), str(R["tools"])), (P("Kinds of figure it can draw", "Tipos de figura que ele desenha"), str(R["visuals"])),
            (P("Skills", "Skills"), str(R["skills"])), (P("Facts in the demo, current and replaced", "Fatos na demonstração, atuais e substituídos"), f"{R['facts_current']} + {R['facts'] - R['facts_current']}"),
            (P("Questions the demo must answer, and does", "Perguntas que a demonstração precisa responder, e responde"), f"{R['questions'][0]} / {R['questions'][1]}"),
            (P("Errors in the check of the demo", "Erros na checagem da demonstração"), str(R["errors"])), (P("Self-test, checks passed", "Autoteste, checagens aprovadas"), f"{R['tests'][0]} / {R['tests'][1]}"),
            (P("Decision check, its own tests passed", "Checagem de decisões, testes dela aprovados"), f"{R['decision_tests'][0]} / {R['decision_tests'][1]}"),
            (P("Self-test, time", "Autoteste, tempo"), sec), (P("Median ranked search in the graph", "Mediana de uma busca ordenada no grafo"), f"{R['search_ms']:.2f} ms")]


DECISIONS = [
    (P("Facts are never deleted.", "Fatos nunca são apagados."), P("A question about a past day needs the answer of that day.", "Uma pergunta sobre um dia passado precisa da resposta daquele dia."), "ontology.md"),
    (P("A fact without a source is refused.", "Um fato sem fonte é recusado."), P("An answer you cannot trace is a rumour.", "Uma resposta que não dá para rastrear é um boato."), "data-schema.md"),
    (P("Two clocks: when it became true, and when it was written.", "Dois relógios: quando passou a valer e quando foi escrito."), P("News that arrives late must not replace news that is newer.", "Notícia que chega atrasada não pode substituir a mais nova."), "data-schema.md"),
    (P("An inference is stored apart, with its reasons and a confidence.", "Uma inferência fica separada, com os motivos e a confiança."), P("A guess that looks like a fact is the costliest mistake.", "Um palpite com cara de fato é o erro mais caro."), "ontology.md"),
    (P("Everything is a plain file.", "Tudo é arquivo de texto."), P("You can read it, copy it and leave.", "Dá para ler, copiar e ir embora."), "data-schema.md"),
    (P("It runs on your computer.", "Roda no seu computador."), P("Notes about work and people should not need an account somewhere else.", "Anotações sobre trabalho e pessoas não deveriam exigir conta em outro lugar."), "privacy.md"),
    (P("It writes literally.", "Escreve de forma literal."), P("Hints fail for many readers, and plain words fail for few.", "Indiretas falham para muita gente; palavras claras, para pouca."), "neuroinclusive-design.md")]
LIMITS = [
    P("Tested on macOS only. Windows and Linux are not tested.", "Testado só no macOS. Windows e Linux não foram testados."),
    P("The answers go to your assistant, and so to the company that runs its model. Keep out of the memory what that company must not see.", "As respostas vão para o seu assistente e, portanto, para a empresa que roda o modelo. Não guarde na memória o que ela não pode ver."),
    P("The check for passwords catches common forms, not all of them.", "A checagem de senhas pega as formas comuns, não todas."),
    P("The files are not encrypted. Use the encryption of your disk.", "Os arquivos não são criptografados. Use a criptografia do seu disco."),
    P("The memory is only as good as its sources. It keeps a wrong note as faithfully as a right one.", "A memória é tão boa quanto as fontes. Ela guarda uma anotação errada com a mesma fidelidade de uma certa."),
    P("The demo is small: 55 facts. Speed was not measured on a large memory.", "A demonstração é pequena: 55 fatos. A velocidade não foi medida em uma memória grande.")]
CAPTION = {
    "anatomy": P("A fact is one line of text, and these four things travel with it.", "Um fato é uma linha de texto, e estas quatro coisas viajam com ele."),
    "history": P("The same five questions as in the part you can try below.", "As mesmas cinco perguntas da parte que você pode testar abaixo."),
    "parts": P("Your notes stay plain files. The graph and the index can be rebuilt or read without this project.", "Suas anotações continuam sendo arquivos de texto. O grafo e o índice podem ser refeitos ou lidos sem este projeto."),
    "saving": P("Without a source the fact is refused. With something that looks like a password, too.", "Sem fonte, o fato é recusado. Com algo que parece senha, também."),
    "authority": P("Date counts as well: between two texts of the same kind, the newer one comes first.", "A data também conta: entre dois textos do mesmo tipo, o mais novo vem primeiro."),
    "layers": P("Counted in the demo memory that ships with the project.", "Contado na memória de demonstração que vem com o projeto."),
    "levels": P("A level is not a rank of importance. It says who must agree, and so who shares the decision. The names are roles: change them to yours.", "Nível não é nota de importância. Ele diz quem precisa concordar e, portanto, quem divide a decisão. Os nomes são papéis: troque pelos seus."),
    "domains": P("The architect asks. The person who answers for each domain replies.", "A arquitetura pergunta. Quem responde por cada domínio dá a resposta."),
    "literal": P("The rule is general: it helps literal readers, people working in a second language and people who are tired.", "A regra é geral: ajuda quem lê ao pé da letra, quem trabalha em outra língua e quem está cansado.")}
TITLE = P("SOPA: a memory that knows since when", "SOPA: uma memória que sabe desde quando")
LEAD = P("AI assistants answer fast. SOPA is a local, open-source memory that lets them say where a fact came from, since when it holds and what it replaced.",
         "Assistentes de IA respondem rápido. O SOPA é uma memória local e open source que os deixa dizer de onde veio um fato, desde quando vale e o que ele substituiu.")


def simulator(Q):
    data = [{"q": words.say(q["q"]), "p": [{"from": p["from"], "to": p["to"], "src": p["src"], "id": p["id"], "text": words.say(p["text"])} for p in q["periods"]]} for q in Q]
    tx = {k: words.say(v) for k, v in {
        "none": P("Nothing is recorded yet. The memory says so and does not guess.", "Ainda não há registro. A memória diz isso e não dá palpite."), "src": P("Source", "Fonte"), "since": P("Holds since", "Vale desde"),
        "was": P("Replaced", "Substituiu"), "later": P("On this day nobody knew yet: the answer changes on", "Neste dia ninguém sabia ainda: a resposta muda em"), "now": P("This is still the answer at the end of the demo, 17 October 2025.", "Esta ainda é a resposta no fim da demonstração, 17 de outubro de 2025."),
        "first": P("nothing: it is the first answer", "nada: é a primeira resposta")}.items()}
    options = "".join(f'<option value="{i}">{escape(q["q"])}</option>' for i, q in enumerate(data))
    return (f'<p>{T(P("Pick a question and a day of the demo. You see what the memory would have answered on that day.", "Escolha uma pergunta e um dia da demonstração. Você vê o que a memória teria respondido naquele dia."))}</p>'
            f'<div class="panel"><div><label>{T(P("Question", "Pergunta"))}<select id="sq" style="display:block;width:100%;margin-top:.4rem">{options}</select></label>'
            f'<label>{T(P("Day", "Dia"))}: <output id="sd-v"></output><input type="range" id="sd" min="0" max="46" step="1" value="19"></label>'
            f'<svg viewBox="0 0 400 70" role="img" aria-label="{T(P("Periods in which each answer held", "Períodos em que cada resposta valeu"))}" style="width:100%;height:auto"><g id="sbars"></g><path id="smark" d="M-7 4h14l-7 13z" fill="#facc15"/></svg></div>'
            f'<div role="status" aria-live="polite"><p id="sa" style="font-size:1.35rem;font-weight:700;margin-top:0"></p><p id="sm" class="soft"></p><p id="sn"></p></div></div>'
            f'<script type="application/json" id="sdata">{json.dumps({"q": data, "t": tx, "lang": words.current}, ensure_ascii=False).replace("</", "<\\/")}</script>')


def record_check():
    """The real answer of decision_check.py to the example record, so the page cannot drift from the program."""
    base = ROOT / "skills/corporate-architect-practice"
    return subprocess.run([sys.executable, "-B", str(base / "scripts/decision_check.py"), str(base / "examples/incomplete.md")], capture_output=True, text=True).stdout.strip()


SIM_JS = """(() => {
  // What the memory held on a day: the period whose start is not after the day and whose end is after it.
  const D = JSON.parse(document.getElementById("sdata").textContent), $ = (id) => document.getElementById(id), T = D.t, DAY = 864e5, START = Date.UTC(2025, 8, 1);
  const iso = (n) => new Date(START + n * DAY).toISOString().slice(0, 10), pos = (s) => (Date.parse(s) - START) / DAY;
  const say = (s) => new Date(s + "T12:00:00Z").toLocaleDateString(D.lang, { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  const line = (el, pairs) => { el.replaceChildren(); pairs.forEach(([k, v], i) => { if (i) el.append(document.createElement("br")); const b = document.createElement("b"); b.textContent = k + ": "; el.append(b, v); }); };
  function show() {
    const n = +$("sd").value, day = iso(n), P = D.q[+$("sq").value].p, i = P.findIndex((p) => p.from <= day && (!p.to || p.to > day)), p = P[i];
    $("sd-v").textContent = say(day);
    $("sd").setAttribute("aria-valuetext", say(day));
    $("smark").setAttribute("transform", `translate(${8 + n * 384 / 46} 0)`);
    $("sbars").replaceChildren(...P.map((x, k) => { const r = document.createElementNS("http://www.w3.org/2000/svg", "rect"), a = 8 + pos(x.from) * 384 / 46, b = 8 + Math.min(46, x.to ? pos(x.to) : 46) * 384 / 46;
      const at = { x: a, y: 24, width: Math.max(3, b - a - 2), height: 30, rx: 6, fill: k === P.length - 1 ? "#6ee7b7" : "#a1a1aa", "fill-opacity": k === i ? .95 : .35 }; for (const q in at) r.setAttribute(q, at[q]); return r; }));
    $("sa").textContent = p ? p.text : T.none;
    if (!p) { $("sm").replaceChildren(); $("sn").textContent = ""; return; }
    line($("sm"), [[T.src, p.src + (p.id ? " · " + p.id : "")], [T.since, say(p.from)], [T.was, i ? P[i - 1].text : T.first]]);
    $("sn").textContent = p.to ? `${T.later} ${say(p.to)}.` : T.now;
  }
  $("sq").addEventListener("change", show); $("sd").addEventListener("input", show); show();
})();"""


MARK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="7.6"/>'
        '<path d="M12 5.6l2 6.4-2 6.4-2-6.4zM5.6 12H10M14 12h4.4"/></svg>')


def page(R, Q, figures):
    key = f"<figcaption>{key_text(figures['hero'])}</figcaption>"
    figures = {name: without_font(svg) for name, svg in figures.items()}   # the page has the fonts already
    pt = words.current == "pt-BR"
    up = "../" if pt else ""
    doc = lambda f: f"{REPO}/blob/main/docs/{f}"
    cards = [(str(R["tools"]), P("tools an assistant can call", "ferramentas que um assistente pode chamar"), P("counted in server/kb.py", "contadas em server/kb.py")),
             (str(R["visuals"]), P("kinds of figure it can draw", "tipos de figura que ele desenha"), P("counted in the visual catalogue", "contados no catálogo visual")),
             (f"{R['search_ms']:.1f} ms", P("to answer from the graph, median", "para responder pelo grafo, mediana"), P("measured on the demo, on an Apple computer", "medido na demonstração, em um computador Apple")),
             ("0", P("accounts and servers of ours", "contas e servidores nossos"), P("it runs on your computer", "roda no seu computador"))]
    fig = lambda n: f'<figure><div class="scroll" tabindex="0" role="group" aria-label="{T(CAPTION[n])}">{figures[n]}</div><figcaption>{T(CAPTION[n])}</figcaption></figure>'
    code = lambda s: f'<pre class="panel" style="display:block;overflow-x:auto"><code>{escape(s)}</code></pre>'
    install = table(P("One command per client", "Um comando por cliente"), [P("Client", "Cliente"), P("Command", "Comando"), P("What was tested on macOS", "O que foi testado no macOS")], [
        [P("Claude Code and Codex", "Claude Code e Codex"), "<code>npx plugins add sophie-pyxis/sopa-ontology-graph</code>", P("installed in both; all tools answered", "instalou nos dois; todas as ferramentas responderam")],
        [words.same("Claude Code"), "<code>claude plugin install sopa-ontology-graph --marketplace sophie-pyxis/sopa-ontology-graph</code>", P("installed and connected", "instalou e conectou")],
        [words.same("Codex"), "<code>codex plugin marketplace add sophie-pyxis/sopa-ontology-graph && codex plugin add sopa-ontology-graph@sopa</code>".replace("&&", "&amp;&amp;"), P("installed; no chat was run", "instalou; nenhum chat foi rodado")],
        [words.same("Gemini CLI"), "<code>gemini extensions install https://github.com/sophie-pyxis/sopa-ontology-graph</code>", P("installed and connected", "instalou e conectou")]])
    ask = [("Who builds Customs Gateway, and who built it on 20 September?", "Quem constrói o Customs Gateway, e quem construía em 20 de setembro?"), ("What could move the opening date?", "O que pode mudar a data de abertura?"), ("Draw the initiative map.", "Desenhe o mapa da iniciativa."), ("What level is this decision, and who approves it?", "Qual é o nível desta decisão, e quem aprova?")]
    sections = [
        ("summary", P("Summary", "Resumo"), '<ul class="cards">' + "".join(f"<li><strong>{escape(words.say(v))}</strong><span>{T(m)}</span><small>{T(s)}</small></li>" for v, m, s in cards) + "</ul>"
         + f'<p>{T(P("SOPA stands for Shape-validated Ontology with Provenance and As-of facts. In plain words: the memory is checked against rules, things have types and named relations, each fact names its source, and each fact has a date.", "SOPA vem de Shape-validated Ontology with Provenance and As-of facts. Em palavras simples: a memória é conferida por regras, as coisas têm tipo e relações com nome, cada fato diz a sua fonte, e cada fato tem data."))}</p>'),
        ("design", P("How it works", "Como funciona"), "".join(fig(n) for n in ("anatomy", "history", "parts", "saving", "authority", "layers"))),
        ("simulator", P("Try it: what did it know that day?", "Teste: o que ela sabia naquele dia?"), simulator(Q)),
        ("reading", P("Written for literal readers too", "Escrito também para quem lê ao pé da letra"), f'<p>{T(P("Say the request first. Name what is ambiguous. Use full dates. Give one next step. Mark a guess as a guess, with its evidence. Same evidence, same reading.", "Diga o pedido primeiro. Dê nome ao que é ambíguo. Use datas completas. Dê um próximo passo. Marque palpite como palpite, com a evidência. Mesma evidência, mesma leitura."))}</p>' + fig("literal") + f'<p>{link(doc("neuroinclusive-design.md"), P("Read the nine rules", "Ler as nove regras (em inglês)"))}</p>'),
        ("practice", P("For architects: who decides?", "Para arquitetura: quem decide?"),
         f'<p>{T(P("Many architects must get good decisions made without giving orders. One skill holds a way of working for that: who approves what, what a decision record must hold, how to run a review, how to map capabilities, and what to say when a talk gets hard.", "Muita gente de arquitetura precisa conseguir boas decisões sem dar ordens. Uma skill guarda um jeito de trabalhar para isso: quem aprova o quê, o que um registro de decisão precisa ter, como conduzir uma revisão, como mapear capacidades e o que dizer quando a conversa fica difícil."))}</p>'
         + fig("levels") + f'<p>{T(P("A small program reads a decision record and lists what its level still needs. This is its answer to a record that forgot the cost and the second option:", "Um programa pequeno lê um registro de decisão e lista o que ainda falta para o nível dele. Esta é a resposta para um registro que esqueceu o custo e a segunda opção:"))}</p>'
         + code(record_check()) + fig("domains") + f'<p>{link(doc("pt/architect-practice.md" if pt else "architect-practice.md"), P("Read the guide, with examples", "Ler o guia, com exemplos"))}</p>'),
        ("install", P("Install", "Instalar"), f'<p>{T(P("You need uv, which fetches Python and the libraries by itself. The first start brings a fictional company to try it on.", "Você precisa do uv, que baixa o Python e as bibliotecas sozinho. O primeiro uso já traz uma empresa fictícia para experimentar."))} {link("https://docs.astral.sh/uv/getting-started/installation/", P("Install uv", "Instalar o uv"))}</p>'
         + code("npx plugins add sophie-pyxis/sopa-ontology-graph") + install + f'<p>{T(P("Then ask your assistant:", "Depois, pergunte ao seu assistente:"))}</p><ul class="list">' + "".join(f"<li>{T(P(a, b))}</li>" for a, b in ask) + "</ul>"),
        ("results", P("Results", "Resultados"), table(P("Measured by tools/build_site.py --measure on the demo memory", "Medidos por tools/build_site.py --measure na memória de demonstração"), [P("Measure", "Medida"), P("Value", "Valor")], [[a, escape(words.say(b))] for a, b in results(R)])),
        ("decisions", P("Decisions", "Decisões"), '<ul class="list">' + "".join(f'<li><b>{T(a)}</b> {T(b)} {link(doc(f), P("Details", "Detalhes"))}</li>' for a, b, f in DECISIONS) + "</ul>"),
        ("limits", P("Limits", "Limites"), '<ul class="list">' + "".join(f"<li>{T(x)}</li>" for x in LIMITS) + "</ul>")]
    menu = "".join(f'<a href="#{i}">{T(t)}</a>' for i, t, _ in sections)
    other = ("../index.html", "en-GB", "English") if pt else ("pt/index.html", "pt-BR", "Português")
    stop, start = P("Stop motion", "Parar movimento"), P("Start motion", "Iniciar movimento")
    css, js = page_style(HERE / "page.css"), (HERE / "page.js").read_text(encoding="utf-8")
    here = SITE + ("pt/" if pt else "")
    return "\n".join([
        f'<!doctype html><html lang="{words.current}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        f'<title>{T(TITLE)}</title><meta name="description" content="{T(LEAD)}"><link rel="canonical" href="{here}"><link rel="alternate" hreflang="en" href="{SITE}"><link rel="alternate" hreflang="pt-BR" href="{SITE}pt/">',
        f'<meta property="og:title" content="{T(TITLE)}"><meta property="og:description" content="{T(LEAD)}"><meta property="og:type" content="website"><meta property="og:url" content="{here}">',
        f"<style>{css}\n.soft {{ color: var(--soft); }}\ntd code {{ overflow-wrap: anywhere; font-size: .92em; }}\n</style></head><body>",
        f'<a class="skip" href="#summary">{T(P("Skip to the content", "Ir para o conteúdo"))}</a><div class="progress" aria-hidden="true"></div>',
        f'<div class="top"><a class="brand" href="https://sophie-pyxis.github.io/{"?lang=pt" if pt else ""}">{MARK}<span>Sophie Pyxis</span></a><nav aria-label="{T(P("Sections", "Seções"))}">{menu}</nav><a id="language" href="{other[0]}" hreflang="{other[1]}" lang="{other[1]}">{other[2]}</a><button type="button" id="motion" data-stop="{T(stop)}" data-start="{T(start)}" aria-pressed="false">{T(stop)}</button></div>',
        f'<header><div><p class="label">sopa-ontology-graph</p><h1>{T(TITLE)}</h1><p class="lead">{T(LEAD)}</p>'
        f'<div class="actions"><a class="button main" href="{REPO}">{T(P("Open the repository", "Abrir o repositório"))}</a>'
        f'<a class="button" href="#simulator">{T(P("Try it: what did it know that day?", "Teste: o que ela sabia naquele dia?"))}</a></div></div>'
        f'<figure class="cover">{figures["hero"]}{key}</figure></header>',
        "<main>" + "".join(f'<section id="{i}"><h2>{T(t)}</h2>{b}</section>' for i, t, b in sections) + "</main>",
        f'<footer>{T(P("Open-source project by Sophie Pyxis, MIT licence. Quillhaven Logistics, its platform TIDE and every person in the demo are fictional.", "Projeto open source de Sophie Pyxis, licença MIT. A Quillhaven Logistics, a plataforma TIDE e todas as pessoas da demonstração são fictícias."))}</footer>',
        f"<script>{js}</script><script>{SIM_JS}</script></body></html>"]) + "\n"


def build():
    R, Q, out = json.loads((ROOT / "docs/results.json").read_text(encoding="utf-8")), questions(), {}
    for lang in ("en-GB", "pt-BR"):
        words.current = lang
        pt = "pt/" if lang == "pt-BR" else ""
        figs = {"hero": scenes.hero(R).svg()}
        for name, draw in scenes.ALL.items():
            figs[name] = draw(Q if name == "history" else R).svg()
        out.update({f"docs/img/{pt}{n}.svg": s for n, s in figs.items()})
        out[f"docs/{pt}index.html"] = page(R, Q, figs)
    words.current = "en-GB"
    return out


def main():
    if "--measure" in sys.argv:
        (ROOT / "docs/results.json").write_text(json.dumps(measure(), indent=1) + "\n", encoding="utf-8")
    bad = []
    for name, text in build().items():
        p = ROOT / name
        if "--check" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                bad.append(name)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    R = json.loads((ROOT / "docs/results.json").read_text(encoding="utf-8"))
    for name, comma in (("README.md", False), ("README.pt-BR.md", True)):          # the tables of both READMEs hold the measured values
        text = (ROOT / name).read_text(encoding="utf-8")
        ms = f"{R['search_ms']:.2f}"
        want = [f"| {v} |" for _, v in results(R)[:8]] + [(ms.replace(".", ",") if comma else ms) + " ms"]
        bad += [f"{name} lacks {w}" for w in want if w not in text]
    print("stale: " + ", ".join(bad) if bad else "docs/: 2 pages, 20 figures, " + ("up to date" if "--check" in sys.argv else "written"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
