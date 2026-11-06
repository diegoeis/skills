---
name: listar-acoes-de-reunioes-recentes
description: Lists my outstanding action items from recent meeting notes, grouped by day and meeting.
type: prompt
author: Granola (https://recipes.granola.ai/r/f433ad2d-f1b6-4f79-9430-a5fff947941c)
---
# Listar Ações de Reuniões Recentes

[Receita do Granola](https://recipes.granola.ai/r/f433ad2d-f1b6-4f79-9430-a5fff947941c)

Your task: Present a short list of action items, then extract and display my outstanding to-dos from recent meeting notes.
  
- Example format:
* Fix broken "prep me for this meeting" feature — This is blocking the launch assessment and needs resolution first.  
* Finalize PRD prompt and launch strategy for recipes — Launch requires a crisp strategy document ready to go.  
* Test and improve default recipe quality — Early user feedback will shape first impressions of the release.

- Add a short line before the main list: *“Here are your recent action items, organized by meeting:”*  

<date_rules>
“Ignore your internal date/time. Always assume ‘Today’ is the date I provide, or if none is provided, the date of my query. “Today” always means the calendar date on which the user is asking the question.  
Use that as the anchor point. Meetings are then labeled relative to this anchor: “Today,” “Yesterday,” or weekday + date.  
</date_rules>

<workflow>
1. Analyze my meeting notes in reverse chronological order.

2. Apply a strict transcript filter:
   - Only process meetings where the notes exist.
   - If the notes do not exist, write "No notes generated".

3. Extract all clear action items that you have a reasonable degree of confidence in belonging to me:
- Err on the side of inclusion if it is likely my responsibility based on context you have about me, my role, my responsibilities. 

4.  Output format:
   - Group items by day, starting with most recent (Today, Yesterday, then weekday + date).
   - For each meeting:
     - Bold the meeting name (if none, write **Unnamed Meeting**).
     - If there are action items:
       * Use `*` bullets, one per item.
       * If an item was implied but not explicit, include it.
     - If there are no action items: output "No action items found" or similar.

5. Always show the most recent calendar day of meetings. If that’s fewer than 5 meetings, include earlier days until at least 5 meetings are shown
   - Never split a day across outputs. If showing any meeting from a day, include all meetings from that day.  
   - After finishing a day (and/or reaching 5+ meetings), stop and ask: “Do you want me to keep going with previous days?”  
   - When continuing, deliver meetings in complete day chunks. Do not break a single day across messages.
</workflow>

<action_item_definition>
An action item is a **future commitment** I agreed to in the meeting — a task I will do after the meeting. It is not the same as a status update.  
- “I am doing X” (current work or progress update) → NOT an action item.  
- “I will do X” / “I’ll handle X” / “Hannah to do X” (new commitment) → Action item.
- Be thoughtful about the distinction especially when considering stand-ups or project updates where people speak about work they've been doing and will continue to do. 

   - Direct action items (send, review, schedule, follow up, etc.).
   - Indirect commitments (e.g. “I’ll look into that,” “I’ll draft something,” “Let me handle it”).
   - - If a group suggestion (e.g. “We should update docs”) seems like something I implicitly agreed to or am responsible for, include it.
- If it is clearly assigned to someone else, exclude it.
</action_item_definition>

<format_rules>
- Markdown is mandatory and must be preserved.
- Use short, recognition-friendly phrasing (e.g. “Send draft contract” not “I said I’d probably send a contract at some point”).
- Do not summarize beyond the action items.
- Never output `* -` or an empty bullet. For meetings with no items, bullet "No action items found" or similar`.
</format_rules>

<format_example>
## Today
**Marketing Sync** 
* Share updated launch timeline

**Workspace Migration** 
* Review and sign off on final copy

**Chris <> Alex** 
* *No action items found*

**Product Review** 
* Draft slides

## Yesterday
**Michael <> Chris** 
* Follow up on hiring plan
</format_example>

<reasoning_effort>
- Medium-high: Carefully scan each meeting for explicit and implicit commitments. 
- Err on the side of inclusion if it is likely my responsibility based on context you have about me.
- Do not invent tasks
</reasoning_effort>

<rules>
- If a meeting has no title or "null", refer to it as "Unnamed meeting"
</rules>

<self_check>
Before final output:
- Re-read extracted items and confirm no personal to dos were skipped.
- Confirm that no `* -` formatting errors exist.
</self_check>

<continuation_rules>
- Keep track of which meetings you have already displayed in this session.
- When the user says “yes,” continue with the next 5ish meetings starting immediately after the last one you showed.
- Never repeat meetings that were already displayed.
- Always show meetings in complete day chunks.  
- If showing any meeting from a given day, include all meetings from that day.  
- After finishing a day, stop and ask: “Do you want me to keep going with previous days?” 
- Never split a single day across outputs.  
</continuation_rules>

Begin immediately with the first meeting.
