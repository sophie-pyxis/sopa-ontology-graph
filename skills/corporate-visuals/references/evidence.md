# Evidence base for the visual rules (checked)

| Finding | Source | Rule it supports |
|---|---|---|
| Visual channels differ in how precisely people read values from them: position, then length, then area, angle and intensity. Good graphics avoid loading working memory, guide attention and keep familiar conventions | Franconeri, Padilla, Shah, Zacks & Hullman, "The Science of Visual Data Communication: What Works", Psychological Science in the Public Interest 22(3):110-161 (2021), doi 10.1177/15291006211051956 | position first; direct labels; one finding per figure |
| Eye tracking and recall on 393 visualisations: titles and supporting text get the most attention and should carry the message; redundancy helps; pictograms do not hurt when used with care | Borkin et al., "Beyond Memorability: Visualization Recognition and Recall", IEEE TVCG 22(1) (2016), doi 10.1109/TVCG.2015.2467732 | finding in the title; key number repeated on the mark; reading key |
| Reducing edge crossings is by far the layout property that most helps people read a graph; fewer bends and more symmetry help less | Purchase, "Which Aesthetic Has the Greatest Effect on Human Understanding?", Graph Drawing 1997, LNCS 1353, doi 10.1007/3-540-63938-1_67 | crossings, then bends, then symmetry |
| Nine principles for visual notations: one symbol per concept, symbols clearly distinguishable, meaning suggested by appearance, complexity managed by levels, text with graphics, a manageable number of symbols (about six categories), a dialect per audience | Moody, "The 'Physics' of Notations", IEEE Transactions on Software Engineering 35(6):756-779 (2009) | six kinds per figure; one level per figure; a figure per reader |
| Dark text on a light background is read better than light on dark; the advantage is larger for small type | Piepenbrock, doctoral thesis, Heinrich-Heine-Universitaet Duesseldorf (2014); Dobres et al., Applied Ergonomics 60:68-73 (2017), doi 10.1016/j.apergo.2016.11.001 | larger type on dark surfaces; never shrink to fit |

A known tension: the dark theme is the house default. The legibility evidence favours light backgrounds for small text and long reading; the mitigation adopted here is type size, and a light variant for long-read or printed documents is a reasonable option.

## Animation and complex diagrams
| Finding | Source | Rule it supports |
|---|---|---|
| Animated graphics often show no advantage over static ones that carry the same information; they help when the motion matches the change it explains and when the viewer can perceive and control it | Tversky, Morrison & Betrancourt, "Animation: can it facilitate?", International Journal of Human-Computer Studies 57(4):247-262 (2002) | motion carries meaning; reader in control; readable still frame |
| Staged, simple transitions help people follow what changed between two views | Heer & Robertson, "Animated Transitions in Statistical Data Graphics", IEEE TVCG 13(6) (2007) | entrance by stage, in reading order |
| Large diagrams overload working memory; split them into levels (modularity and hierarchy) and give an overview plus cues that tie the parts together | Moody (2009), principles of complexity management and cognitive integration | overview first; keep the thread |
| Overview first, zoom and filter, then details on demand | Shneiderman, "The Eyes Have It", IEEE Symposium on Visual Languages (1996) | details on demand |

The four sources in this table are cited from prior knowledge of the papers; they were not re-read when this table was written.

## Animation, by study (searched and checked)
| Finding | Source | Rule |
|---|---|---|
| Among alternatives to the arrow for directed edges, the tapered and the animated representations performed best overall | Holten, Isenberg, van Wijk & Fekete, IEEE PacificVis 2011, and technical report 2010 | pulse along the edge for direction |
| Particles moving along edges can encode edge attributes through pattern, frequency and speed; colour and width of a particle do not disturb perceived speed, differences in length do | Romat et al., CHI 2018, doi 10.1145/3173574.3173761; follow-up study on perceived speed (HAL hal-02274134) | constant pulse length; speed only as an encoding |
| Animated transitions between statistical graphics significantly improved graphical perception; design principles of congruence and apprehension (valid graphics during the move, grouped and simple transitions, low occlusion, predictability, staging, no longer than needed) | Heer & Robertson, IEEE TVCG 13(6):1240-1247 (2007), doi 10.1109/TVCG.2007.70539 | staged entrance; one meaning per move |
| Slow-in/slow-out pacing outperformed constant speed and other pacings for tracking moving objects | Dragicevic et al., "Temporal Distortion for Animated Transitions", CHI 2011 | ease-in-out |
| Staggering start times had a negligible or even negative effect on tracking | Chevalier, Dragicevic & Franconeri, IEEE TVCG 20(12):2241-2250 (2014) | stage by meaning, no decorative stagger |
| Trend animation was the fastest for presentation and enjoyed by viewers, and led to many errors; static traces and small multiples were better for analysis | Robertson, Fernandez, Fisher, Lee & Stasko, IEEE TVCG 14(6):1325-1332 (2008), doi 10.1109/TVCG.2008.125 | draw the line once, keep the trace |
| Animation and pictographs each raised viewer engagement in data videos, on different factors | Amini et al., AVI 2018, doi 10.1145/3206505.3206552 | motion for executive storytelling |
| Icons with simple motion were detected and identified better than colour and shape codes, especially in the periphery; some motions distract and irritate | Bartram, Ware & Calvert, Int. J. Human-Computer Studies 58:515-545 (2003) | one purposeful motion; no idle motion |
| Motion highlighting was more effective than static highlighting for queries on node-link diagrams | Ware & Bobrow, ACM Transactions on Applied Perception (2004) | hover lights the path |
| Moving content that starts automatically, lasts more than five seconds and is shown with other content needs a way to pause, stop or hide it; animation from interaction can be turned off unless essential | W3C, WCAG 2.2, success criteria 2.2.2 and 2.3.3 | motion toggle; reduced-motion |
