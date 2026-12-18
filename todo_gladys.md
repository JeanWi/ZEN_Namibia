## Jans comments

### Try out, curious to know
- What happens if you run with lower time resolution. It might not even matter that much -> try out, this can reduce your computation time a bit.
- 


### Way forward/next steps
- Postprocess the electricity imports of the no-h2 cases and cap the yearly imports at those values for the h2 cases.
- Make sure that the cost of electricity lines are not counted double. as far as I see it, currently the capex is counted in both directions.
- For the h2 integrated scenarios, I suggest to remove the NAM_HYPHEN node and instead allow for H2 production at all other nodes and a simple pipeline from all nodes to NAM_COAST at which you can export H2
- FOr the H2 island scenarios, I also suggest to remove the NAM_HYPHEN node and have an isolated greenfield system. This system mirrows the integrated one, but has no electricity imports, no electricity demand and now existing technologies and no options to build electricity lines. Essentially, you allow of PV, wind, battery and H2 production at all nodes, but no electricity transport. H2 still needs to be transported through pipelines to NAM_COAST for export. This way you have a fair comparison between the island and the integrated scenarios.
- I like the scenario definitions!


### Storyline
- I think there is now a lot of potential, and I think you can be happy with what you have now.
- If possible I would like to move towards talking about the storyline and how results are presented, so you'll get less comments on the code, and more on the report. 
- Think about how you can present the trade-offs between h2 production and access, e.g. in terms of total cost and/or in terms of investments required.
