# The wide view: one decision, six domains

Each team sees its own part. The architect's use is to see the parts together. Run a level 3 or higher decision through all six rows. Most rows end in "no effect": write that, it is a result.

| Domain | Ask | Usual hidden risk | Artifact |
|---|---|---|---|
| Integration | what depends on this, and through which contract? | direct dependence on an old system: any change there breaks others | dependency map; versioned contracts |
| Data | whose data moves, where to, who can read it, for how long? | real personal data in a test environment | classification; lineage |
| Cloud | where does it run, and why there? | the cost of moving data between providers | placement criteria with the transfer cost |
| AI | which data may a model read? who checks the answer? | teams using a model with no contract or review | AI policy; reference design |
| Security | what does this open? | an interface without proper sign-in | access rules; audit trail |
| Cost | what makes the bill grow? | cost rising faster than use | cost by workload and team; alerts on the unusual |

Give each open question an owner by role. The architect asks it; the domain's owner answers it.

## Two checks on data
- **One word, two meanings.** A "customer" of sales and one of support can be two things. Do not force one definition. Keep each meaning in its own area, with a clear border, and say which one a report uses. [B4]
- **Who owns this table?** As a rule of thumb, the service that writes to it. More than one writer means that nobody owns it yet. [B2]

## Replacing an old system
Put a contract around it, move one use at a time, and remove the old part when nothing calls it. New services never depend on behaviour of the old system that nobody wrote down.

## AI: what the architect decides, and what they do not
| Decides | Leaves to the teams |
|---|---|
| which data may be used, and for what | the model for one feature |
| the standard patterns and when each applies | prompts and tuning for one product |
| how token cost is measured and limited | the pipeline of one team |
| how behaviour is observed and wrong answers are caught | daily performance of one product |

| Pattern | Fits | Watch |
|---|---|---|
| **Look up, then answer** (RAG) | questions on the company's own documents | access rights must follow each document into the index |
| **Agent that calls tools** | work across several systems | instructions hidden in what it reads; cost hard to predict; needs limits, logs and a fixed fallback |
| **Fine-tuning** | a style or a narrow task the first pattern cannot reach | training data needs a legal basis; the model needs upkeep |
| **AI inside a product** | suggestions, drafts, sorting | a person confirms anything that affects someone's health, money or rights |

Start with the simplest pattern that fits. Fine-tuning rarely comes first. Treat a wrong answer as an expected failure to design for, not as a surprise.

*[B…]: the book and the pages are in [books.md](books.md).*
