# Metered Generation Cost Probe

## Confirm the price before you generate

- Read the price from the service itself before you generate anything, and use its balance or history display as the source for what an item costs.

- Treat a support chat answer about price as unverified until one generated item shows the same cost in the balance or history display.

- Treat each entrance inside one product as a separate price, since one route can bill while another route in the same product stays free.

- Write down the expected cost for one item and for the whole batch before you start, and keep that expected cost visible while you work.

## Probe one item, then batch

- Generate one item first, and read the balance or history display again right after it.

- Start the batch only when the cost you observed for that one item matches the cost you expected.

- Keep the batch small enough that one wrong price cannot burn the whole budget, and check the balance again after each small group.

- Start a fresh probe when you change the model, the size, the quality, the route, or the account, and do not carry the old probe result across the change.

## Stop when the cost breaks the premise

- Stop generating at once when the probe costs more than the premise allowed, and confirm with the user before you generate anything else.

- Report the cost you observed in plain numbers, name the route you used, and say how many items ran before you stopped.

- Never switch to a different route mid-batch to escape a charge without probing that route first.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Check the remaining free quota and the balance before you plan a batch, and size the batch to fit what is left.

- Reuse an item you already generated instead of regenerating it when the same image or clip still answers the need.

- Ask the user to confirm the route and the expected cost when the free entrance is unclear, and generate nothing until that is settled.
