# REA Immunity — what to build when everything can be reverse-engineered

*Research + strategy report for MindMapApp. Written 2026-12-20.*

> **One-line thesis:** You cannot make code un-copyable — you can only arrange the
> business so that everything valuable lives in what the code *touches*, not in the
> code itself. REA recovers artefacts (binaries, UIs, schemas). It cannot recover
> state accumulated through time, trust, atoms, or cryptographic authority.
> **Give away the artefact; sell the relationship.**

---

## 1. The actual 2026 threat model (what REA really is)

The research (not hype) says the following:

1. **Decompilers got hands.** LLM agents (Claude Code, Codex, Cursor) now drive
   Ghidra, IDA Pro, Binary Ninja, radare2, Frida, jadx *autonomously* through MCP
   tool servers — listing functions, following xrefs, renaming symbols, one tool
   call at a time. Hex-Rays shipped an **official open-source IDA MCP server on
   25 Sep 2026**, letting many agents share one analysis database. GhidraMCP
   community servers expose 200+ tools.
2. **The volume is real.** Of new public GitHub repos tagged with reverse
   engineering, ~21.3% mention AI/LLM/MCP/agents (counted Nov 2026, up from 2.2%
   in Q1 2023). Open decompilation models exist (LLM4Decompile, ~7.3k stars,
   refines Ghidra pseudocode).
3. **The second cloning vector is cheaper than RE:** *vibe-coding*. A competitor
   doesn't even need your binary — they screenshot your UI and rebuild feature
   parity in a weekend. Head starts "that used to last quarters now last days."
4. **Where REA still fails:** heavily obfuscated/virtualized code (the agent
   "reads the protection, not the program"), **server-side code** (never
   shipped — nothing to decompile), per-user personalised state, encrypted
   private data, live processes, physical operations, and networks of people.
5. **Legal architecture matters:** UK analysis (Talk Think Do, 2026) notes
   statutory decompilation rights (CDPA ss.50B/50BA) belong to *a lawful user of
   a copy of a program*. A SaaS customer never holds a copy of the server
   software — so keeping value off-device is both technical and legal protection.
6. **Practitioner consensus:** obfuscation, signing, anti-tamper are speed bumps
   against an agent-connected decompiler. The only durable design rule is
   *"anything you ship to a user's device will be read and explained by an agent —
   design on that basis."*

**The bar to meet is therefore not** "can they read my code?" (they can).
**It is:** "if a well-funded stranger read every byte I ship and rebuilt it
perfectly and offered it free for six months — *what would stop my users from
leaving, and what would the clone still not have?*"

If the honest answer is "nothing," the moat is a head start. If the answer is
"their data, their collaborators, our signatures, our update cadence" — you are
REA-immune *by construction*, because none of those things exist inside the
binary to be scavenged.

---

## 2. Taxonomy: the seven unscavengeable asset classes

Everything an REA agent can extract from a shipped client: algorithms, shaders,
constants (`spec_constants.py`), schemas (`scene.json`), prompt strings, API
endpoints, UI flows. All of it is public. Everything in the seven classes below
is **structurally absent from the client**, so there is nothing to extract no
matter how good the agent gets.

| # | Class | Why REA can't touch it | Examples |
|---|-------|------------------------|----------|
| 1 | **Privately accumulated data** | Data is generated *inside the relationship*, over time. It never exists in the shipped artefact. Clones start cold and stupid. | user map histories, edit telemetry, feedback loops, domain corpora |
| 2 | **The network itself** | A clone inherits zero users, zero liquidity, zero relationships. Cold-start is a *structural*, not technical, barrier. a16z's framing: code devalues; "reusable networks" — shared state, identity, reputation — are the new absolute scarcity. | collab graphs, marketplaces, communities |
| 3 | **Process & freshness** | REA copies a snapshot. If the value is the *next* update, the clone is born stale. Selling the stream, not the artefact. | living atlases, curation cadence, moderation, model retraining |
| 4 | **Atoms** | Hardware, logistics, site access, scanning crews. Structurally slower to copy than anything made of electrons. | capture fleet, exclusive partnerships, TPM/hardware |
| 5 | **Trust, brand, accountability** | A named, accountable entity. "Customers keep paying for: a result they care about, someone accountable when delivery fails, and a trusted path to the product" (Rogoff). The Revlon analogy: the formula can be white-labelled; the cultural weight cannot. | brand, reputation, verified identities |
| 6 | **Cryptographic authority** | Anyone can copy the file. **Nobody can copy the signature on the file.** In an age of infinite AI-made copies, provenance flips from feature to product. | C2PA Content Credentials (v2.3, Dec 2025), SynthID (20B+ images watermarked by Google), signing keys, timestamps |
| 7 | **Regulatory & compliance position** | Certifications, audits, licensed records, legal frameworks — obligations a clone cannot fulfil because it has no accountable legal body behind it. | EU AI Act Art. 50(2) (effective 2026-08-02), California SB 942 (Jan 2026), ISO, sector licences |

**Multiplier: velocity.** REA always copies yesterday's build. If you ship
weekly, a perfect clone is perpetually two releases behind. Weak alone; powerful
piled on top of classes 1–7.

Note how these compound: a **watermarked splat** (6) inside a **marketplace**
(2) whose **transaction history trains the matching engine** (1) under a
**compliance-grade provenance record** (7) is a product whose *scavenged client*
is a hollow shell — which is exactly what Sketchfab-without-trust never managed
to be.

---

## 3. Architecture doctrine: "thin shell, thick soul"

How to build MindMapApp so that the shipped client being fully readable **does
not matter**:

1. **Assume the client is already on GitHub tomorrow.** Write that on the wall.
   Then: is there anything in the client you'd actually miss? In the current app
   the answer should be *no* — the renderer, layout constants, shaders and CLI
   hooks are commodity surface. Treat them as marketing.
2. **Keep the valuable brain behind an API.** Pricing, matching, ranking,
   AI-grounding, personalisation models, licensing decisions run server-side.
   "A thin client that presents results and collects input reveals little that a
   competitor could not see by using the product."
3. **Per-user models never ship.** A layout/cognition model trained on a user's
   own edit + attention telemetry is the purest class-1 moat: the weights live on
   your servers, the training signal only exists inside the relationship, and the
   client can be fully open and still be unable to reproduce it.
4. **Make the API a controlled boundary.** Authenticate every call, rate-limit
   per account, return only the fields the client needs (verbose responses expose
   your data model), monitor for scraping-shaped traffic.
5. **Server-verified, short-lived entitlements.** No meaningful offline license
   decisions in the client; ephemeral tokens; optional machine binding. Client
   checks are theatre against an agent with a debugger.
6. **Client-side-encrypt user graphs (per-user keys).** "We *cannot* read your
   map" is simultaneously a trust magnet (class 5) and a defensive architecture:
   a scraped API yields undecryptable blobs. Privacy as moat.
7. **Sign everything you export.** ed25519/C2PA manifests on `scene.json` and
   exported HTML viewers; native watermarks on splats/GLBs at capture/export
   time (methods exist and are published — WATER-GS, arXiv 2412.05695;
   GaussianMarker, NeurIPS 2024; NGS-Marker for partial-subset theft).
8. **Publish the format, own the hub.** Make `scene.json` a documented open
   interchange spec (the glTF/USD playbook). Counter-intuitive but central:
   openness *destroys* any competitor's reason to reverse-engineer you, while
   concentrating the network (2), the signing registry (6) and the update
   streams (3) in *your* service. You monetise the canonical hub, not the
   schema.
9. **Move on a cadence.** Public changelog, weekly value drops. The clone is
   forever chasing a moving target it can only see in the past.

---

## 4. Ideas for MindMapApp, ranked by moat strength × feasibility

### Tier 1 — buildable on the app as it exists today

**Idea 1 — Verified Maps: chain-of-thought with chain-of-custody.** *(classes 6, 5, 7)*
Every export — `scene.json`, HTML viewer, PDF, splat — carries a signed manifest:
author, org, timestamp, edit lineage, and *which nodes were AI-generated vs.
human-approved*. The free viewer shows a "✓ signed by …, verified at …" badge and
a public verification URL at your hub.
- **Why it's commercially safe:** a clone can render the map but cannot mint
  signatures in your registry. The registry *is* the product.
- **Why it lands now:** the EU AI Act's machine-readable marking duty bit in
  August 2026; boards need auditable records of AI-assisted decisions. A 3D
  signed reasoning map is *compliance evidence people will actually use*.
- **Impact:** you define the trust layer for human–AI reasoning artefacts.

**Idea 2 — Live War Rooms: multiplayer spatial thinking.** *(classes 2, 1)*
Real-time shared 3D sessions: vote/annotate nodes, decisions attach to named,
signed participants; the meeting's consensus map becomes a first-class record.
- The Slack lesson from the research: a clone with identical features and zero
  existing rooms is *functionally inferior*, not just marketing-inferior.
- The telemetry (how teams argue, converge, re-cluster topics) is a class-1
  dataset nobody can scrape.

**Idea 3 — Open-source the client, sell the cloud.** *(classes 2, 1, 3)*
Deliberate inversion of "protecting the code": ship the Python repo publicly.
- Cost: zero (REA would publish it anyway — publish it *yourself* and take the
  brand credit, class 5).
- Gain: total developer trust ("nothing to hide"), the Obsidian playbook (app
  free, sync/collab/verification paid), and your client becomes the ecosystem's
  plugin surface instead of a competitor's target.
- Under REA, **the only defence that scales better than secrecy is irrelevance
  of the secret.**

**Idea 4 — Ask-Your-Graph: private answer engine on attention data.** *(class 1)*
Beyond text retrieval: learn from *spatial* behaviour — what gets dragged
together, what's zoomed-and-held, what keeps re-linking. That attention record
exists only in your users' accounts. The server-side model that turns it into
"what did I decide about X, and why" never ships.
- Competitors can copy the question box; they cannot copy three years of nobody-else-has-it signal.

### Tier 2 — services where the app is the funnel, not the product

**Idea 5 — Spatial Capture Bureau (scanning-as-a-service).** *(classes 4, 1, 3)*
A crew + pipeline that Gaussian-splats real sites — construction handover,
insurance claims, heritage preservation, emergency-response plans — delivered as
*watermarked, signed* MindMapApp maps.
- The app is a free viewer; the business is atoms + exclusive access + a growing
  private corpus of a country's built environment.
- Nobody "reverse engineers" a scanning fleet or a standing contract with
  councils/insurers. Every job also *renews* the map (process, class 3).

**Idea 6 — Living Atlases.** *(classes 3, 5)*
Curated, continuously-updated 3D knowledge maps sold by subscription to
verticals (industry maps of NZ, disaster-response site plans, infrastructure).
The artefact is copyable the day it's published; the *delta stream* is the
product. "You can have last month's map for free — forever."

**Idea 7 — Provenance Marketplace for splats/GLBs.** *(classes 2, 6, 1)*
Creators upload captures; every asset is natively watermarked at ingest; buyers
get licence receipts; every trade builds reputation scores and matching data.
- Solves the theft problem REA creates (watermark extraction proves origin even
  after partial-subset reuse) *while being* a triple-compound moat: liquidity,
  trust and transaction data all live outside the client.

**Idea 8 — The Priority Ledger ("arXiv of thought").** *(classes 6, 7, 2)*
Commit–reveal claims: hash a scene (or any idea artefact), timestamp the hash,
store the proof — **without revealing the content**. Prove you thought of X on
date D.
- This is the direct *counter-industry* to REA: in a world where everything can
  be copied, the scarce good is **proof of originality**. Companies need
  independent-conception evidence (trade-secret defence, inventorship disputes).
- Sell certificates + verification queries. Blue ocean: almost nobody serves
  "proof of priority" for non-patentable knowledge work.

**Idea 9 — REA-immunity tooling for others.** *(classes 5, 7)*
Productise your own doctrine: clone-detection telemetry, a "submit suspect asset
→ prove its origin" watermark-extraction service, an asset fingerprint registry,
a consultancy ("audit your moat against REA"). When everyone's house is
burning, sell water. You get to *name the enemy publicly* — the strongest possible
brand position (class 5).

### Tier 3 — blue-sky dreams

**Idea 10 — Succession Maps (the retiring-genome problem).**
Boomers are walking out of trades, medicine, engineering and farming with their
mental maps intact. An interview agent + MindMapApp scaffolds an expert's
decision graph into a signed, spatial, queryable institutional record sold to
the org that will need it in 2035. High-touch human service (class 5), per-org
private data (class 1), contractual exclusivity (class 7). Unscavengeable because
the product *is* the relationship. Massive civilizational impact: knowledge
continuity.

**Idea 11 — Cognitive team twins.**
A living model of *how a specific team thinks* — used for onboarding,
simulation ("what breaks if we lose person Y"), and as the permissioned context
layer their AI agents must query. The switching cost here is not technical
(AI makes migration faster — Bessemer) — it's *organisational*: the humans built
their work around the twin. That is the one switching cost vibe-coding cannot
migrate in a day.

**Idea 12 — Give the format to a standards body; keep the certification.**
Donate `scene.json` + the viewer to a Khronos-style consortium. Then run the
*"MindMap-verified"* certification logo (the Bluetooth model). Standards spread
your architecture; **certification programs are regulatory-position moats
(class 7) that cannot be cloned** — a clone cannot issue your certificate because
it isn't you.

**Idea 13 — Credentialing spatial reasoning.**
Proctored skill assessments + a public credential registry for spatial/visual
thinkers (a genuinely under-measured human capability). Registries are pure
class-6+7: the exam bank is copyable, the *credibility of the list* is not.

---

## 5. REA-immunity scorecard for the current app

| Feature (ships today) | REA exposure | Verdict |
|---|---|---|
| PySide6/moderngl renderer, shaders | fully readable in any build | Commodity. Open-source it (Idea 3). Don't defend the indefensible. |
| `spec_constants.py` tuning values | visible in any shipped build | Same — the *taste* of the tuning compounds via telemetry, not the numbers. |
| `scene.json` schema | will be scraped via the viewer/export anyway | Publish it as the open standard (Idea 12) before someone scrapes it into a "compatibility" fork. |
| HTML viewer export | client-side by definition | Add signature + verify-against-hub beacon (Idea 1) — turns each exported file into an ambassador for the registry. |
| GLB/splat pipeline | assets walk out of any install | Watermark at capture/export (Idea 7) — turns your leakage problem into your marketplace moat. |
| `MINDMAP_*` env hooks, CLI | public by design | Fine. Automation surface = adoption, not risk. |
| graphify-out + `sessions/` reasoning maps | **never ships** — lives only here | This is already a class-1 flywheel. Your own methodology (session maps, decision ledger D-numbers) is publishable brand + sellable process (Idea 9). |
| The idea of the app itself | copyable in a weekend | Correct — which is why every Tier-1+ idea above puts value where screenshots can't reach. |

---

## 6. The commercially-safe offer formula

Across all sources, the same three things are what customers keep paying for and
what no agent can extract from a binary:

> **a result they care about · someone accountable when it fails · a trusted path to it** (Rogoff)

Operationalised as a rule of thumb:

> **Sell verbs, not nouns.** Syncing, verifying, certifying, updating,
> connecting, matching, scanning, deciding-with — these are processes at a
> distance, performed by an accountable entity. Nouns (binaries, files, UIs,
> schemas) are copies waiting to happen.

Before launching any feature, ask: *if this were perfectly cloned and free for
six months, would the class-1/2/3/4/5/6/7 asset behind it still be the reason
users stay?* If not, redesign the feature until it is, or don't ship it as the
flagship.

---

## 7. Sequenced next steps

1. **Threat-model afternoon.** List everything the client ships; mark each
   "public by default"; for each, answer "so what?" in one line. Delete any
   client-side trust decision that survives no good answer.
2. **Signing v1 (weeks):** ed25519 signature embedded in `scene.json` + viewer
   export, "verify" URL to a minimal hub (the first server the app ever had).
   This single step moves the business from class-6-upwards and creates the
   wedge for everything else.
3. **Decide the open-source posture** (recommend: client goes open *after* the
   hub exists, so the network is yours first).
4. **Watermark research spike:** port WATER-GS/GaussianMarker concepts into the
   splat export path; validate robustness against your own LOD/atlas pipeline —
   that pipeline distortion is precisely what an attacker would exploit.
5. **One living-atlas pilot** in a domain you can personally access (one council,
   one insurer, one heritage site): atoms-first proof of Idea 5/6 economics.
6. **Publish the doctrine** (this document, condensed, as a public essay:
   "Reverse Engineer This"). In the REA era, being the *named authority on
   immunity* is itself the moat — brand before product.
7. **Measure moat strength quarterly:** % of users with ≥1 collaborator;
   in-app data generated per account; atlas subscription renewal; signature
   verifications per exported file.

---

## 8. Sources consulted

- AI RE tooling state: dev.to "AI Reverse Engineering in 2026" (MCP agent
  stacks); younngju.dev RE-tools 2026 deep dive; xhack.io; buttondown/devirt
  (LLM4Decompile stats, 2026-11-18 count); hieg.se "Reverse Engineer Anything"
  (Hex-Rays IDA MCP, 2026-09-25; ACL 2026 COBOL recovery pipeline).
- Moat theory: getstarted.hk "Can a competitor copy your software in one day";
  molfar.io 7 Powers; solidmatics "Building moats when anyone can code";
  stormy.ai vibe-coding moats; techflowpost a16z/Eddy Lazzarin "reusable
  networks"; buildmvpfast (Ryan Hoover quote; Bessemer on AI-weakened vs
  org-switching costs); onlyfoundrs "Technical Moats Are Dead"; themoat.com
  marketplace liquidity; stork.ai "AI-proof businesses".
- REA economics of payment: ai.joaoqueiros.com (Duncan Rogoff — result,
  accountability, trusted path).
- Architecture/protection: talkthinkdo.com UK AI-RE guide (SaaS vs shipped
  copies; ss.50B/50BA); nhimg.org anti-RE glossary/FAQs; TheLinuxCode thin vs
  thick clients 2026.
- Provenance: C2PA spec v2.3 (Dec 2025) & implementation guide (Aug 2026);
  EU AI Act Art. 50(2); California SB 942; SynthID scale (20B+ images);
  blissdrive/aiwatermarkhub strip-attack analysis.
- Splat watermarking research: WATER-GS (arXiv 2412.05695), GaussianMarker
  (NeurIPS 2024), NGS-Marker (native, partial-infringement robust).
- PKM landscape: Tana/Heptabase/Readwise/Obsidian comparisons (2026 pricing and
  positioning — notably: incumbent PKM tools are text-first, none own a
  spatial-provenance layer).
