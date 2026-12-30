---
title: Skills that ship with SOPA
updated: 2025-10-17
---
# Skills that ship with SOPA

## corporate-architect-practice

Use when an architect without formal authority needs a way of working - which level a decision has and who approves it, whether a decision record is complete, an architecture review board, a weekly rhythm, a capability map, a stakeholder map, a golden path, a risk register, the first 90 days in a role, or how to handle a technical conflict, a loyalty test, growing scope or the accusation of blocking. Triggers - "what level is this decision", "who approves this", "check this ADR", "prepare the review board", "capability map", "stakeholder map", "how do I say no to this", "they say I am blocking", "I only react to requests", "first weeks in the role", "nível da decisão", "quem aprova", "revisar esse ADR", "mapa de capacidades", "mapa de stakeholders", "como digo não", "estou só reagindo", "primeiros 90 dias".

## corporate-architecture-diagrams

Use when drawing or reviewing an architecture or data diagram (C4 context, containers, environments, cloud, data flow, lineage, personal-data zones, capability map, sequence) in any artifact, doc or deck. Gives the layout grammar (where each box goes, order, grouping), a dark-theme colour system with clearly distinct kinds, arrow and label rules, and renders the figure with kb_diagram.

## corporate-artifact-standard

Use whenever creating or revising any artifact for work (doc, deck, page, dashboard, diagram, design, brief, team message), or when asked to make one clearer or better looking: dark theme, polished visuals (C4, TOGAF, BIAN, infographics), executive-first content, principal-level architecture, plain business English.

## corporate-artifact-to-repo

Use when the owner wants a Claude artifact kept in a repository - "artifact to repo", "put this design in the repo", "design by pull request", "export the architecture", "design changelog", "levar o artefato para a repo", "transformar o artefato em arquivo da repo", "submeter o design por PR", "exportar a arquitetura", "changelog do design" - or when an architecture page (source, products or general) is ready for review. Exports the design page (one page that opens with the executive summary) and its token-dense markdown mirror, checks that the two say the same and that the charter's design check passes, places them in the working tree and prepares the pull request. Never pushes without the owner's explicit OK.

## corporate-exec-comms

Use for anything written for other people at work - team messages, emails, Teams or Slack posts, meeting recaps, status reports, decision papers, escalations, steering committee decks, artifact and diagram text, tickets and access requests, articles and LinkedIn posts - and for "write this to my team", "make this ready for the executives", "escreve essa mensagem pro time", "faz o recap". Writes UK business English in the executive register (not simplified), picks the right format for the situation, pairs it with visuals, and checks it with kb_comms_check.

## corporate-jira

Use before creating, renaming, splitting or reviewing any epic, task or card in Jira or another tracker - "create a card", "rename this ticket", "standardise the names", "review the backlog", "new epic", "padronizar nomes", "novo épico", a drafted title. Gives the one naming grammar (epic, initiative card, other cards), where the vocabulary of streams, sources, themes and steps lives, the rules for moving a card on evidence, and checks a title with kb_title_check.

## corporate-memory

Use first, before answering, whenever a request touches the user's work - its platform, initiative, sources, architecture rules, ticket keys, project people, or "our" decisions, meetings, plans, risks and artifacts ("what did we decide", "who builds X", "what changed", "o que mudou", "quem decide", "lembra disso", "remember this"). Queries the local sopa memory, applies its truth model and language rules, and saves confirmed conclusions back to it.

## corporate-ontology

Use when the user asks to see, extend or check the ontology of their work memory, or when the memory needs a concept it cannot express - "ontology", "new entity type", "new relation", "new rule", "shape", "competency question", "the graph cannot answer this", "validate the graph", "kb_check failed", "model this in the graph", "ontologia", "novo tipo de entidade", "nova relação", "pergunta de competência", "validar o grafo". Gives the method (scope by competency questions, reuse before inventing, a small upper layer, stored vs derived, constraints as shapes), the change procedure and the checks that must pass.

## corporate-panel

Use when the user asks to run, refresh, rebuild or check their own daily work report - "my panel", "daily report", "rebuild my dashboard", "what should I do today", "am I doing well?", "what do people think of my work", "my progress over time", "evidence vault", "meu painel", "report diário", "estou indo bem?", "minha evolução" - or when a scheduled task says to run the morning panel. A personal, private, long page - who the owner is on the project, what to do today, deadlines, load, every source, the people around the work, the mirror. Callable by name as corporate-panel. Pulls the owner's tracker issues and calendar, merges them with the last run's data, rebuilds the page with the plugin's builder and updates the artifact. Reads only - sends no message and changes no ticket.

## corporate-people-reading

Use when the user shares or asks about a meeting, thread, message, their own draft or a colleague's behaviour and wants it read explicitly - tone and subtext, what people want, whether it is good or bad for the user, how far to trust someone, their own part, how a draft will land before it is sent, how to protect themselves and how to reply. Triggers - "what did they mean", "what is the tone", "is this good or bad for me", "can I trust", "how should I reply", "how will this sound", "before I send", "make it more direct", "what did I agree to in this meeting", "how do I raise this with", "office politics", "o que ele quis dizer", "qual o tom", "isso é bom ou ruim", "posso confiar", "como responder", "antes de enviar", "como vai soar", "o que ficou pra mim", a pasted chat, ticket or email thread, a meeting transcript.

## corporate-podcast

Use when the user wants a page they can hear - a daily panel, a report, a lesson, a meeting preparation - as one continuous recording, or asks for "the podcast", "the audio", "today's episode", "read this page to me as a class", "o podcast do painel", "a aula do dia", or to update a page that already has a recording. Writes a class about the page (what each figure claims, why, where it misleads, what to do next), records it with open voices on this computer, checks that sound and page say the same, and keeps one episode per day.

## corporate-standards

Use before writing or reviewing any architecture, design, data pipeline, code, pull request, ticket or technical message, and when someone asks "does this follow our standards", "is this allowed" or "do we need an exception": validates it against the charter (principles P1 to P8), the platform's decision records (ADRs) and the team's working agreement, and proposes an Exception where it differs.

## corporate-visuals

Use whenever an output needs a diagram, chart, icon or other visual (architecture, data flow, lineage, personal-data zones, environments, roadmap, gantt, kanban, burndown, KPI tiles, decision matrix, executive deck, doc figure, interactive explainer, animation), or when someone asks which visual fits a question. Picks the visual with kb_visual_pick, renders it with kb_diagram on the right surface (page, board, Docs, Slides, Mermaid) with a reading key, uses only official or free icons with their licence notes, and checks it with the browser QA.

## corporate-weekly

Use when the user asks for the weekly brief on their platform or initiative for a project manager, sponsor or leadership meeting - "weekly brief", "weekly report", "status for the PM", "this week's update", "leadership agenda", "brief semanal", "report semanal", "resumo da semana" - or when a scheduled task says to run it. Writes a very high-level block (status, one sentence, what to look at first, dates ahead, done this week, risks, next week), checks it, builds the page it is copied from and leaves a ready draft; also builds the cumulative leadership agenda. Never sends without the user's word. Callable by name as corporate-weekly.
