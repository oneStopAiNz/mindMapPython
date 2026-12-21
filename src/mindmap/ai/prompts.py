"""Prompt templates for the video distiller's five chat passes (2026-12-21).

Split out of plan_schema.py to keep that module inside the 500-line cap and
because the templates are content, not data shaping. plan_schema re-exports
every name so `from mindmap.ai.distill import ...` / `plan_schema.MAP_USER`
callers are unaffected.

Conventions these prompts must keep (small-model robustness):
  * every placeholder is ANGLE-BRACKETED text — models echo it verbatim, and
    plan_schema._is_placeholder drops any value still wrapped in <...>;
  * each pass opens with a phrase unique to itself; the tests' fake clients
    (and any future router) dispatch on those markers: "slice of a video
    transcript" (MAP), "chronological module outline" (OUTLINE), "module
    outline of one video" (REDUCE), "one connected argument" (LINK),
    "lack a one-line explanation" (NOTES);
  * short: one schema line per level, rules after the schema, never both a
    schema and prose restating it."""

MAP_SYS = (
    "You mine lecture transcripts for mind-map material. Reply with ONLY a "
    "JSON object, no prose, no code fences. Every value must be REAL words "
    "taken from the transcript — never copy the descriptive text from the "
    "schema example below."
)
MAP_USER = (
    "From this slice of a video transcript, list the main topics discussed.\n"
    '{{"topics":[{{"title":"<real short topic name>","note":"<what the speaker '
    'actually says about it, one line>","time":"<mm:ss>"}}],'
    '"relations":[{{"from":"<real topic>","to":"<real topic>",'
    '"kind":"causes|because|leads_to|contrasts_with|exemplifies|has_attribute",'
    '"note":"<few words>"}}],'
    '"props":[{{"name":"<real object>","prompt":"<text-to-3D description of a '
    'scene object symbolising this slice>"}}]}}\n'
    "Angle-bracket values above are descriptions, not content — replace them "
    "with real words from the transcript. Rules: 3-8 topics; a title states the "
    "claim or thing being discussed (subject + verb when possible), never "
    "'Introduction' or 'Overview'; every topic carries a one-line note; at most "
    "4 relations inside this slice; exactly 1 prop. Transcript slice:\n"
)
# Outline pass (structure first, cheap for small models): numbered topics in,
# a chronological module skeleton out — pure index assignments, no prose JSON.
OUTLINE_SYS = (
    "You structure lecture material into a study outline. Reply with ONLY one "
    "JSON object, no prose, no code fences. Use ONLY real words from the list."
)
OUTLINE_USER = (
    "Group these timestamped lecture topics into a chronological module "
    "outline.\n"
    '{{"modules":[{{"title":"<module name, 2-6 words>",'
    '"gist":"<one plain line: what this module teaches>",'
    '"topics":[<topic numbers>]}}]}}\n'
    "Angle-bracket values are descriptions to REPLACE with real words. Rules: "
    "4-7 modules that follow the video's order; every topic number lands in at "
    "most ONE module; a topic that fits nowhere is dropped, not forced; module "
    "titles name what the module teaches (never 'Introduction'). Topics:\n"
)
REDUCE_SYS = (
    "You are a mind-map architect. Reply with ONLY one JSON object exactly "
    "matching the schema — no prose, no markdown. Use ONLY real facts from the "
    "material; never copy the descriptive text in the schema."
)
REDUCE_USER = (
    "Turn this module outline of one video into ONE mind-map plan.\n"
    '{{"subject":"<the overall subject, a few real words>",'
    '"sections":[{{"title":"<module name, 2-6 words>","summary":"<one plain '
    'line of what the module teaches>","subsections":[{{"title":"<concept the '
    'module teaches>","note":"<why it matters, one line>","points":[{{'
    '"title":"<claim, definition or example as a short assertion>",'
    '"note":"<one plain supporting line>"}}]}}],'
    '"prop":{{"name":"<single concrete scene object>","prompt":'
    '"<text-to-3D description>"}}}}],'
    '"relations":[{{"from":"<topic>","to":"<other topic>",'
    '"kind":"causes|because|leads_to|contrasts_with|exemplifies|has_attribute",'
    '"note":"<few words>"}}]}}\n'
    "Angle-bracket values are descriptions to REPLACE with real words — do not "
    "echo them. Rules: keep every outline module as its own section in outline "
    "order (4-7 sections); 2-5 subsections per section, at most 4 points per "
    "subsection; merge and rename topics freely, but use only facts from the "
    "numbered topic list; every section needs a summary and every point a "
    "note; one concrete 3D prop per section; a later pass adds cross-links, so "
    "output only the 2-4 relations you are sure about.\nOutline:\n"
)
# Cross-link pass: focused, tiny output, coverage contract instead of a ceiling.
LINK_SYS = (
    "You connect the parts of a knowledge map. Reply with ONLY one JSON "
    "object, no prose, no code fences."
)
LINK_USER = (
    "The sections of one lecture mind-map should read as one connected "
    "argument. Add cross-links between them.\n"
    '{{"relations":[{{"from":"<node id>","to":"<node id>",'
    '"kind":"causes|because|leads_to|contrasts_with|exemplifies|has_attribute",'
    '"note":"<why, a few real words>"}}]}}\n'
    "Angle-bracket values are descriptions to REPLACE. Rules: use ONLY node "
    "ids from the list; link DIFFERENT top-level sections (subsection ids are "
    "also fine); prefer ideas far apart in time; every link carries a kind "
    "and a short note; 4-10 links; never invent an id. Node list:\n"
)
# Notes pass: accessibility — every bare box gets a plain one-liner.
NOTES_SYS = (
    "You write plain, newcomer-friendly glosses for mind-map nodes. Reply "
    "with ONLY one JSON object, no prose, no code fences."
)
NOTES_USER = (
    "Some nodes of a lecture mind-map still lack a one-line explanation. "
    "Write each note in plain words a newcomer can follow, inferred from the "
    'node title and its outline neighbours.\n{{"notes":[{{"id":"<node id>",'
    '"note":"<one plain line>"}}]}}\n'
    "Angle-bracket values are descriptions to REPLACE. Every id in the list "
    "gets exactly one note. Nodes:\n"
)
