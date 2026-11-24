# Report template

Write the report in Markdown. Put it where the project keeps such things (a `REVIEW.md`, a `tasks/` file, or the reply itself if the user asked only for a verdict).

```markdown
# Plasma Polish: <scope>, <date>

**Scope**: <surfaces reviewed>. **Not covered**: <anything skipped, and why>.
**Checks**: plasmalint <n> floor / <n> reflex / <n> notes · contrast <n> failing pairs · qmllint <result>.
**Verified by**: <reading code | running the checks | rendered previews | owner screenshots>.

## Top fixes
The 3–5 changes that improve the most for the least work, each one line with a link to its finding.

## Findings

### <Component>

#### F1 · Floor · <short title in plain words>
- **What the user sees**: <the symptom, in their terms>
- **Why it matters**: <who is affected and how>
- **Fix**: <exact change, with a code block when it's code>
- **Where**: `path/to/file.qml:123`
- **Verified**: <yes: how | no: what to look at>

#### F2 · Reflex · …

## Owner decisions
Questions only the owner can answer (taste, defaults, scope), each with a recommended answer.

## How to re-check
The exact commands to rerun the checks and look at the result, without installing anything.
```

Rules for the report:
- Rank Floor before Reflex before Finish; inside a tier, by how many users it hurts.
- One finding per root cause. "Fourteen literal font sizes in Lap Time" is one finding listing the lines.
- Never claim something was rendered or tested if it wasn't.
- Quote numbers you measured (contrast ratios, sizes, timings); don't estimate them.
