# Security review of an application

How to find out whether an application keeps people's data and money safe (standard §7.9). It fits any language and any
team, one person included. The authority is OWASP's Application Security Verification Standard, version 5.0.0 [ASVS]:
the numbers in the last column are its requirements. "Our own" marks what no source gives.

## In short

- Ask first what the application has. Read only those parts below.
- Each part says what must hold and how to try it. Trying means doing what an attacker would do, on a test copy.
- Write one of four answers for each row: **holds** (and how you know), **missing**, **not there**, **not checked**.
- "Not there" and "not checked" are different answers. A list of files is not a check.
- A fault that can come back gets one test, and the same mistake is looked for elsewhere [SSDF, RV.3].

## What does your application have?

| It has | Read |
|---|---|
| Accounts or a sign-in | [Signing in](#signing-in), [Sessions](#sessions-and-requests-from-other-sites) |
| Records that belong to someone | [Who may see and do what](#who-may-see-and-do-what). Start here: faults here were the largest group in the study [STUDY] |
| Text, addresses or files from outside | [Text from outside](#text-from-outside), [Files and addresses from outside](#files-and-addresses-from-outside) |
| Payments, credits, stock or limits | [Money, limits and doing it twice](#money-limits-and-doing-it-twice) |
| Webhooks or an API for others | [Webhooks and API keys](#webhooks-and-api-keys) |
| A web server on the user's own computer | [A local server](#a-local-server) |
| An AI model that can use tools | [AI with tools](#ai-with-tools) |
| Any of these | [Secrets, errors and set-up](#secrets-errors-and-set-up), and standard §7B for packages and builds |

## Who may see and do what

| What must hold | How to try it | ASVS |
|---|---|---|
| Every request for a record is checked on the server: may this person see or change this one? | With two accounts, ask as one for the other's record by its number. Also change and delete it | 8.2.2, 8.3.1 |
| Every admin action is checked on the server, not only hidden on the page | Call it as an ordinary account | 8.2.1 |
| Everything needs a sign-in, except a short written list | Call each address with no session | 8.2.1 |
| Who the person is comes from the session, never from the request | Send another person's number, role or team in the body | 8.3.1 |
| Only named fields can be written | Add `role`, `owner` or `price` to an ordinary save | 15.3.3 |
| An answer holds only the fields the page needs | Read the raw answer, not the page | 8.2.3, 15.3.1 |
| Customers' data are kept apart in every query, file, cache and job | Use two customers, and look at exports and background jobs too | 8.4.1 |
| If the browser speaks to the database itself, the database has a rule for each table and each action | Ask the database directly, without the site | 8.2.2, 8.4.1 |
| A right that was taken away stops working at the next request, or the delay is written down | Take it away while the person is signed in | 8.3.2 |

Answer "not found" and not "forbidden" when even the existence of a record is private (our own).

## Signing in

A maintained provider or library is safer than your own sign-in (our own). What remains yours:

| What must hold | How to try it | ASVS |
|---|---|---|
| Passwords are stored with a slow password hash such as Argon2id | Read the code and one test row | 11.4.2 |
| Long passwords are allowed, known leaked ones are refused | Try a very common password | 6.2.1, 6.2.4, 6.2.12 |
| Many wrong attempts are slowed down, without locking the real person out for good | Send 100 wrong passwords | 6.3.1 |
| Admins need a second factor, checked on the server | Skip the page that asks for it | 6.3.3 |
| Codes and links for a new password, an email check or an invitation are random, short-lived and work once | Use one twice, use an old one, use one for another account | 6.4.1, 6.4.3 |
| Nobody learns whether an address has an account | Compare the words, the status and the time of both answers | 6.3.8 |
| Signing in with another service checks `state` and `nonce`, uses PKCE, and returns only to addresses registered exactly. PKCE is recommended for clients with a secret too [RFC9700] | Change `state`, repeat an answer, change the return address | 10.2.1, 10.4.1, 10.5.1 |
| A signed token is accepted only with the expected algorithm, key, sender, receiver and time | Change one of each | 9.1.1, 9.1.2, 9.1.3, 9.2.1, 9.2.3 |

## Sessions and requests from other sites

| What must hold | How to try it | ASVS |
|---|---|---|
| The session cookie is `Secure`, `HttpOnly` and `SameSite`, with the `__Host-` name where possible | Read the answer's headers | 3.3.1, 3.3.2, 3.3.4 |
| Signing in makes a new session | Compare the cookie before and after | 7.2.4 |
| After signing out, a copy of the cookie does not work any more | Copy it, sign out, send it again | 7.4.1 |
| A session ends after a set time, and all can be ended at once | Wait, or change the clock of a test | 7.3.2, 7.4.5 |
| "Remember me" follows the same rules | The same tries | 7.3.2, 7.4.1 |
| A change is never made by GET, and only for a request from your own site | Send the form from another address | 3.5.1, 3.5.3 |
| Other sites may read answers only when they are on an exact list | Send a foreign `Origin`, and `null` | 3.4.2 |
| Other sites cannot frame the page | Read `frame-ancestors` in the policy | 3.4.6 |
| The page never forwards to an address taken from the request | Try `//example.com` and a backslash | 3.7.2 |

## Text from outside

| What must hold | How to try it | ASVS |
|---|---|---|
| Queries take values as parameters, for SQL and for other databases | Send a quote, and an object where a text is expected | 1.2.4 |
| No shell. A program is started with a list of arguments | Send a name with `;` and `$(...)` | 1.2.5 |
| Text is never run as code or as a template | Send `{{7*7}}` | 1.3.2, 1.3.7 |
| Text is shown as text. Where HTML is allowed, a maintained library cleans it | Save `<img src=x onerror=...>`, then open every page that shows it, the admin's too | 1.2.1, 1.3.1, 3.2.2 |
| Links from users start with `https:` or `http:` | Save a `javascript:` link | 1.2.2 |
| A content security policy without `'unsafe-inline'` for scripts is the second lock, not the first | Read the header | 3.4.3 |
| Data are read as plain JSON with a fixed shape. Objects of a language are never loaded from outside | Send fields and types you do not expect, and `__proto__` | 1.5.2, 15.3.6 |
| A message between windows is accepted only from a known origin | Send one from another page | 3.5.5 |

## Files and addresses from outside

| What must hold | How to try it | ASVS |
|---|---|---|
| Size, number and real type of an upload are checked. An archive is checked before it is unpacked | A huge file, a wrong ending, a zip that grows | 5.2.1, 5.2.2, 5.2.3 |
| Files are stored under names you make, outside the site's folder, and never run | Upload a page with a script and open it | 5.3.1, 5.3.2 |
| A file is sent with its own type, `nosniff` and as a download unless it must be shown. SVG is cleaned | Open an SVG with a script | 1.3.4, 3.2.1, 5.4.1 |
| Storage is private. A link to a file is checked or short-lived | Open the link signed out | 8.2.2 |
| No path is built from the request | Send `../` and an absolute path | 5.3.2 |
| When the server opens an address from outside, it allows known hosts, or else refuses every private address: at each redirect and for each address found in the page. It connects to the address that it checked [SSRF] | A redirect to `127.0.0.1`, and a page whose logo is at `127.0.0.1` | 1.3.6, 15.3.2 |

## Money, limits and doing it twice

| What must hold | How to try it | ASVS |
|---|---|---|
| Price, discount and right come from the server's own data | Send another price | 2.2.1, 8.3.1 |
| Steps happen in order and cannot be skipped | Call the last step first | 2.3.1 |
| Two presses, or two requests at once, count once | Send 20 at the same moment | 2.3.4, 15.4.2 |
| A change with several parts happens whole or not at all | Break it in the middle | 2.3.3 |
| Costly actions have a limit for each person, a page size, a time limit and a body size | A page of a million, a very large body | 2.4.1, 15.2.2 |
| Nested queries (GraphQL) have a limit of depth and cost, and rights for each field | A query that nests itself | 4.3.1, 8.2.3 |

## Webhooks and API keys

| What must hold | How to try it | ASVS |
|---|---|---|
| The sender's signature is checked over the raw body, with its time, before anything is read | Change one byte, send an old one | Our own |
| The same event twice has the effect of one | Send it again, and two at once | 2.3.4 |
| A paid right begins with the provider's checked message, never with the page after payment. A refund or an end takes it away | Open the success page without paying | 8.3.1 |
| An API key is random, shown once, stored as a hash, limited to what it is for, and can be ended | Use an ended key, and a read key to write | 8.2.1, 11.5.1 |

## A local server

A program with a web page on the user's own computer has more callers than the user. Other computers on the network can
call it when it listens on every address. Websites that the user opens can try too: Chrome asks the user first since
version 142 [LNA], which helps and is not a lock. So (our own) it listens on `127.0.0.1` only, asks for a random secret
made at each start, and refuses an unknown `Host` or `Origin`. Try it from another computer, and from a page of another
site.

## Secrets, errors and set-up

| What must hold | How to try it | ASVS |
|---|---|---|
| No secret in the code, its history, the page, its source maps or a build (standard §7.1) | Search the built files, not only the source | 13.3.1 |
| The application refuses to start without its secrets. An empty one is never a default | Start it without them | Our own |
| `.env`, `.git`, backups and maps are not served | Open them | 13.4.1, 13.4.7 |
| Debug pages are off, and internal documentation is not public | Open the usual addresses | 13.4.2, 13.4.5 |
| A person sees a general error. The details are in the log | Break something on purpose | 16.5.1 |
| When a check fails to run, the answer is no | Make the database or the key server fail | 16.5.3 |
| Logs hold no password, token or private text. Refusals are logged | Sign in wrongly, then read the log | 16.2.5, 16.3.2 |
| Nothing private is in an address | Read the browser's history | 14.2.1 |
| Private pages are sent with `Cache-Control: no-store` | Read the header. Sign out and press Back | 14.3.1, 14.3.2 |
| Only HTTPS, with HSTS. Certificates are checked, in tests too | Open `http://`. Search for switched-off checks | 3.4.1, 12.1.1, 12.2.1, 12.3.2 |
| Secrets and codes come from the system's secure random source. No cryptography of your own | Search for `Math.random` and `random.` | 11.2.1, 11.5.1 |
| Packages: known, locked, old enough, few | Standard §7B | 15.1.1, 15.2.1, 15.2.4 |

## AI with tools

Skip this if no model can act in your application. Text that a model reads can steer it: a web page, a paper, an
email, a file's name, a tool's answer [LLM].

- The server checks every action of the model as it checks a person's, with that person's rights.
- The model gets the fewest tools and data that the task needs.
- An action that cannot be undone, costs money or sends something waits for a person's yes.
- An instruction to the model is not a lock. Try it: put an order into a document that it will read.

## How to end

Name the version that was reviewed, and what nobody tried. For example:

```text
Reviewed: 4f1c2ab, on a test copy, 2 hours.
Missing: a copied cookie works after signing out (7.4.1).
Not there: uploads, payments, AI.
Not checked: the server's own set-up.
```

Look again when one of these parts changes, not by the calendar (our own).

## If an AI tool does the review

It is a useful extra reader and not a proof. In a study of 200 public applications made with AI tools, 90% had a
weakness. Some ways of asking for safer code lowered the number, one raised it, and none ended it [STUDY]. Do the tries
yourself.

## Sources (read 2026-12-26)

- [ASVS] [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS)
- [SSRF] [OWASP, preventing server-side request
  forgery](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [SSDF] [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final)
- [RFC9700] [Best current practice for OAuth 2.0 security](https://www.rfc-editor.org/rfc/rfc9700.html)
- [LLM] [OWASP, prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [LNA] [Chrome, local network access](https://developer.chrome.com/blog/local-network-access)
- [STUDY] [arXiv:2606.23130](https://arxiv.org/abs/2606.23130)
