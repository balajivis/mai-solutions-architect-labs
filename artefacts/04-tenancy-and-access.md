# 04 · Tenancy and access

*Pack part 4. Session: Agent Identity and Scoped Access. The Compliance Hardening session adds the audit and retention lines. Security reads this page first.*

Security's question: what can it touch, and as whom? Write this page so that someone who has never seen your system could check each line against the real configuration.

Lab: `python labs/lab_2_scoped_access.py --dry` shows each line of this page running on the kit's claims copilot.

## 1. Identities

Each agent, how it signs in, and on whose behalf it acts.

| Agent | Signs in as (a person's credentials · a shared service account · its own identity) | Acts on behalf of | Credential lifetime |
|---|---|---|---|
| | | | |

An agent with its own identity still acts for a person. Record both. Give the agent credentials that expire in minutes and are issued for the task. A long-lived key in a file is how the nine-second incident began.

## 2. Permissions

For each identity, what it may read and what it may change, kept as separate lists. One credential should not carry both.

| Identity | May read | May change | Can one credential do both? |
|---|---|---|---|
| | | | |

Make the permission to change as narrow as the job allows: which field, on how many records at a time.

## 3. The worst call

The single most damaging action the agent could take with the credentials it holds today, and what stands between the agent and that action. An instruction in the prompt does not count.

| The most destructive call reachable | |
|---|---|
| The permission does not exist (the strongest control) | |
| A person approves (for actions that cannot be undone; keep the list short) | |
| A limit in code (one record at a time, a cap on amounts, a rate limit, in the tool) | |
| It can be undone (soft deletes, versioned records, backups the agent cannot reach) | |

## 4. Tenancy

How data is separated between teams, customers or regions, and the exact place that separation is enforced.

| What is separated | Separated by | The exact place it is enforced | Before retrieval, or after? |
|---|---|---|---|
| Documents and search | | | |
| Memory | | | |
| Records in the system of record | | | |

The rule is simple and often broken: filter before retrieval, not after. If restricted text was retrieved and then filtered, it has already been in the model's context.

## 5. Attribution

For any action, how you would show which agent took it, for whom, and what it had read.

| Which agent | For whom | What it had read | Where you would look |
|---|---|---|---|
| | | | |

## Audit and retention (added in Compliance Hardening)

| | |
|---|---|
| The audit trail records: who · what it read (with versions) · what it did · which version of model, prompt and index · who approved | which of the five are recorded today? |
| Where the trail is kept | |
| Can the agent write to it or delete from it? Can an engineer quietly change it? | |
| How long the trail is kept | |
| Who may read it | |

## What a good entry looks like

| Too broad | Scoped |
|---|---|
| "Write access to the claims system." The agent can change any field on any claim. A wrong instruction, or a document that tricks it, can reach all of them. | "Set the tier on one open claim." The worst outcome is one wrong tier on one claim, recorded and reversible. That is a risk a board can accept. |

The lessons' design for Tessaly Mutual, in four lines: the copilot signs in as itself, never as a person and never through a shared account. Read and change are kept apart. The write is limited to one field, the tier, on one claim at a time; it cannot approve, deny, pay or delete. Every action records who it acted for and what the agent had read when it acted.

## What the board will press on

Security's four questions:

1. **Identity.** Does the agent have its own identity, or borrow a person's or a shared account?
2. **Read and change.** Which permissions read and which change, and can one credential do both?
3. **The worst call.** What is the most destructive call it can reach, and what stands in front of it besides the prompt?
4. **Attribution.** For any action, can you show who it was for and what the agent had read?

And the hostile one: *your agent's credential is stolen tonight. What can the thief do before you notice?*

Check before you present: every outside call in your contracts page must appear here with an identity.
