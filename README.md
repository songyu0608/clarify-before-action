# clarify-before-action

An Agent Skill for requests that are ambiguous enough to send the work in the wrong direction. It asks only the questions that matter, summarizes the agreed scope, then waits for approval before starting the affected work.

애매한 요청에서 대상과 범위를 임의로 정하지 않는 스킬입니다. 코딩뿐 아니라 조사, 문서 작성, 파일 작업에도 적용합니다.

## Try it

Use [SKILL.md](SKILL.md) with an agent that supports [Agent Skills](https://agentskills.io/specification), following the agent's instructions for registering a skill folder. Keep the folder name `clarify-before-action`. In Codex, you can select the skill by name in the skill picker. You can also paste the instructions into a chat to try the workflow without installing anything.

## Examples

| Request | Ask first | Start only after approval |
| --- | --- | --- |
| “Update that project.” | “Which checkout should I update, and should I preserve local edits?” | Update the agreed checkout. This does not authorize a push. |
| “Research that company.” | “Which company, and are you evaluating it as an employer or as a vendor?” | Research the named company for the agreed purpose. This does not authorize contacting it. |
| “What does ETL stand for?” | No clarification needed. | Answer directly. |

## What it does not do

It does not require confirmation for every clear request, run scripts, or enforce permissions itself. It tells the agent when to ask, wait, and resume. Compliance depends on the agent and does not replace the host's permission controls.
