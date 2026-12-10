# Executive Summary: Can MLB Expansion Plus a Salary Cap and Floor Leave Everyone Better Off?

*One page, plain English. Full paper: `paper/paper.html` (or `paper.pdf`). All model results are estimates; see the paper's Appendix D for the source of every number.*

**The question.** Owners locked out the players on Dec 2, 2026. They want a salary cap ($258.2M) and a minimum payroll, or "floor" ($180.2M), from 2028, with players guaranteed half of league revenue. MLB also plans to add two teams. Is there a deal that leaves owners *and* players better off than today's luxury-tax system?

**The short answer: in our model, expansion reliably helps both sides. MLB's actual package does so in fewer than half of our simulations, and the cap is not what makes it work.**

- **Adding two teams is what creates the gains.** New owners pay entry fees (MLB is reported to want about {{a_fee}} each) and new cities bring new revenue. Players get about 52 new major-league jobs. With no cap at all, expansion left both sides better off in **{{sq_32_both_r}}** of our 20,000 simulations. (Players gain in all of them because we assume they keep their usual share of the new teams' revenue; the uncertainty is on the owners' side.)
- **Without expansion, nobody can win, in our model.** We assume a cap doesn't change how much revenue the league earns, so with 30 teams a cap or floor only moves money from one side to the other. That is an assumption, not a discovery. Owners argue a cap brings cost certainty and better competition, which we don't model.
- **MLB's actual package (cap, floor and expansion) helped both sides in {{cf_32_both_r}} of simulations.** That figure depends on the ranges we chose for uncertain inputs: it runs from {{ps_cf_32_min}} to {{ps_cf_32_max}} under reasonable alternatives. Read it as "not reliable", not as a precise probability. With "escrow", where part of each paycheck is held back in-season, it was {{cfe_32_both_r}}.
- **The expansion fee is a big reason.** If buyers paid the reported $2.5B, the package would help both sides in {{v_exo_cf_32_both}} of simulations. Judging by how fast team values have grown since 2016, a buyer would pay about {{b_fee_club}} per team under a cap and floor. A $2.5B price makes sense for a buyer in only {{cf_32_ask_rational}} of simulations. Smaller fees mean less money for owners to share. Our buyer valuation leaves out things real buyers pay for, such as prestige, tax benefits and real estate, so it may understate what buyers would actually pay.

**What decides who wins.**

1. **How "revenue" is defined.** Players already earn about {{s0_base}} of estimated revenue. If MLB counts revenue more narrowly than the press figure of about $12.9B, a 50/50 split becomes a pay cut. In our simulations it was a cut {{p_split_cut}} of the time, though that share depends on our revenue ranges. MLB's definition is not public.
2. **The expansion fee.** With the fee set at what a buyer would actually pay, each existing owner nets only about {{b_cf_32_perowner}} in today's dollars from MLB's package in our central case (the simulation median is {{cf_32_perowner50}}). At a $1.5B fee, the margin for a deal nearly disappears.
3. **How far ahead you look.** Expansion permanently splits national revenue among more teams, but the fee is paid once. Over 30 years instead of 20, MLB's package stops paying off for existing owners in our central case.
4. **How long the lockout lasts.** A long lockout doesn't make the deal any better. It makes holding out more costly for both sides, so they become more willing to accept.

**Things that surprised us.**

- **A cap doesn't do much for competitive balance.** The floor would add about {{floorwins_p50}} wins a season to the 12 lowest-spending teams. Whether the NHL's 2005 cap improved balance depends on which league you compare it with. The evidence is inconclusive.
- **The union's stipend protects the lowest-paid players almost completely.** It pays up to $30K a month in season, which more than covers lost pay for players shuttling between AAA and the majors. Veterans lose the most money, but they also have the deepest savings.
- **Expansion buyers are paying for rising team values, not profits.** A new team's operating profits are worth roughly nothing over 20 years ({{no_cf_g72_ocf}} under a cap and floor). A $2.5B purchase pays off only if team values grow faster than about {{no_cf_g72_beg}} a year. They did over 2012–2025 ({{fa_12_total}} a year) but not since 2016 ({{fa_16_total}}).
- **New teams take time to compete.** Past expansion teams needed a median of {{cu_med}} seasons to reach an average record.

**Bottom line for each side.**

- *Owners* gain most from expansion with a cap and no floor, but that path almost never helps players ({{cap_32_pgain}}), so it is unlikely to produce a deal.
- *Players* gain from expansion without a cap in every simulation (by our share assumption). Under MLB's cap and floor they gain in {{cf_32_pgain}}, and whether they do depends on how revenue is defined, which they can't yet check.

**The three numbers to watch** are the expansion fee, players' share of the new teams' revenue, and the audited definition of league revenue.

*Independent personal research by Cullen Craig; views are my own and do not represent my employer.*

*Labels: SOURCED = published record; ESTIMATED = model result; ASSUMED = modelling choice (all in `config/assumptions.yaml`). Neutral analysis: no affiliation with MLB or the MLBPA.*
