# Scheduled Post Verification

## Verify a post by direct lookup, not by a list

- Treat absence from a profile list or feed list as unconfirmed, never as proof that a post is missing, because a list can lag a post that went out minutes earlier.

- Before you tell the user a delayed or scheduled post is missing, or ask whether to repost it, read the post back directly through the connector lookup for that post and wait for that result.

- Report a post as missing only after the direct lookup also finds nothing, and name the lookup you ran when you report it.

- When the direct lookup finds the post, correct the earlier report plainly, give the actual publication time and how late it was, and do not ask about a repost.

## Withhold a late post whose copy names a passed time

- Before posting a delayed draft, read its copy for a time reference such as tomorrow morning at a named hour.

- When that named time has already passed, or it collides with a post that is already out, withhold the draft instead of posting it late.

- Report the withholding plainly with the collision, and do not repost the withheld copy without a rewritten version and fresh approval.

## Keep coverage continuous when you move a slot to reservations

- Before you stop a daily posting job for a slot that moves to reservations, list every date and slot from the last job run through the first reservation, and confirm each one has a reservation or a live post planned.

- Stop the job only after that list shows no empty date and slot, and name the first reservation date and the last job-run date when you report the move.

- When the list shows an empty date and slot, prepare the gap fill and get approval for it before you stop the job, and do not leave the gap to fill after the job is stopped.

- Report the covered dates per slot after the move, so a gap is visible before the slot time passes.

## Verify the browser account before a browser reservation, reply or post

- Check which account the browser is signed in as before you start any reservation, reply or post in the browser, and name that account in your check.

- Treat a sign in through the app as no proof for the browser, because an app login does not carry over to the browser.

- Stop before you enter anything when the browser is not signed in, or when it is signed in as a different account, and ask the user to sign in as the target account first.

- Do not enter a reservation, reply or post under the wrong account while you wait, and do not switch accounts yourself when only the user can sign in.

- Verify each reservation one by one after entry, and name the target account with each verified slot when you report it.

- When a scheduled job fails because the site needs an action only the user can take, report the signed in account you found and the target account, and name the blocked slots plainly.

## Available connectors

- [Threads](/opt/hatch/connectors/threads/CONNECTOR.md) for reading back a Threads post and checking whether a delayed post went out.

- [Instagram](/opt/hatch/connectors/instagram/CONNECTOR.md) for reading back an Instagram post or reel and checking whether a delayed post went out.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Check the reservation or schedule list first when a post was scheduled rather than published live, so a scheduled post is not mistaken for a missing live post.
