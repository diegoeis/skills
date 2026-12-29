# skills

AI skills and prompts for product, design, writing and team management work, by Diego Eis. Free to use, copy and adapt.

| Folder | What's inside |
| --- | --- |
| [`area-report/`](area-report/) | Skill: delivery report of an area per cycle. |
| [`profile-analysis/`](profile-analysis/) | Skill: profile analysis of a person from public information. |
| [`eis-writer/`](eis-writer/) | Set of skills that write in the author's voice, from theme research to the draft. |
| [`eis-personal-map/`](eis-personal-map/) | Set of skills that keep the owner's personal map (USER.md and FAQs with their opinions) and answer other agents through `pmap-faq --lookup`. |
| [`eis-meeting-sync/`](eis-meeting-sync/) | Set of two skills (setup + sync) that turn recorded meetings (Granola or Anarlog) into Markdown notes and transcripts, in any folder and with any agent. |
| [`eis-ds-images/`](eis-ds-images/) | Set of two skills for images: `eis-ds-images` (diagrams, charts, drawings in the visual style of eis-ds) and `eis-retro-images` (abstract retrofuturist covers and posters drawn in code). |
| [`prompts/`](prompts/) | Prompts to paste into any AI chat. |

To use a skill, copy its folder into your agent's skills folder. For a set like `eis-writer/` or `eis-personal-map/`, copy the whole folder: its skills share `references/` and `agents/`. For `eis-meeting-sync/`, copy both folders in its `skills/` side by side (see its README). For `eis-ds-images/`, copy only the skill you want from its `skills/`: the two are independent.

Each skill says what it needs (tools, services, language). Read them, take only what helps, and adapt it to your workflow.

Maintaining this repo: see [`maintainers/`](maintainers/).
