# Any person may be credited, only automation is refused

Date: 2027-01-01
Status: accepted

## Context

Standard §6.8 and §6.15 asked for a list of approved identities, and let a repository refuse every co-author line. The
shared check [check-files-and-credits](https://github.com/Vercroft/.github/tree/main/check-files-and-credits)
works differently since v2.2.0: it passes every person with a GitHub noreply address and refuses automation accounts.
The text and the check said two things. §6.8 also banned any wording about tools, which read by the letter forbids a
README to name what the product itself uses.

## Decision

- We will welcome everyone who worked on a change as author or co-author.
- We will refuse automation accounts, credits that name no person, and addresses that are not GitHub noreply addresses.
  A community repository may switch off the noreply part.
- We will keep a list of approved people only where merges deploy by themselves, as part of the deploy gate.
- We will refuse text that credits what a change was made with, and name what a product uses like any other fact.

## Consequences

- A new contributor needs no change to any list.
- A script that uses an ordinary account passes as a person: the check judges the account, not who typed.
- Where merges deploy by themselves, the gate still needs its list.
