<!-- LinkedIn post draft. Body (between the rules) is 250-300 words; check with the word count printed by
     src/paper/render.py. Attach outputs/linkedin/li1..li3 (square 1200x1200 for the feed, 1200x627 for link
     previews). Repo is private until the author makes it public. -->

---
MLB's lockout is being argued as "cap vs. no cap." My simulations suggest the cap isn't what decides whether both sides can win.

I modelled the 2026–27 lockout with 2026 luxury-tax payrolls for all 30 clubs, history on caps, expansions and stoppages, and 20,000 simulated outcomes. The question: can MLB's proposed cap ($258.2M) and floor ($180.2M), plus expansion to 32 teams, leave BOTH owners and players better off than today?

Four takeaways:

1) Expansion creates the gains; the cap mostly splits them. With 30 teams, a cap only redistributes (my model holds revenue fixed). Expansion with no cap: {{sq_32_both}} of runs. MLB's cap + floor + expansion: {{cf_32_both_r}} ({{ps_cf_32_min}}–{{ps_cf_32_max}} depending on assumed ranges).

2) The $2.5B expansion fee is optimistic. At post-2016 growth in team values, a buyer would pay about {{b_fee_club}}. A $2.5B price made sense in only {{cf_32_ask_rational}} of runs. Capping the fee at what buyers would pay cut MLB's package from {{v_exo_cf_32_both}} to {{cf_32_both}}.

3) The deciding number isn't public. Players already earn about {{s0_base}} of estimated revenue, so 50/50 is a raise or a cut depending on how MLB defines "revenue". It was a cut {{p_split_cut}} of the time.

4) Caps do less for balance, and lockouts hurt differently, than advertised. The floor adds about {{floorwins_p50}} wins a season to low-payroll clubs, and the NHL's post-2005 evidence is inconclusive. The union stipend fully covers what 40-man minor leaguers lose, almost none of what veterans lose.

Every number is labeled sourced, estimated or assumed. An independent referee report and my response are in the repo. The code rebuilds every result once you supply the licensed payroll data.

Paper and code: https://github.com/cacraig-cell/mlb-expansion-lockout

Independent personal research; views are my own and do not represent my employer.
---
