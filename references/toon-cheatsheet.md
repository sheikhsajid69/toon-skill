# TOON syntax cheat sheet

TOON (Token-Oriented Object Notation) encodes the exact same data model as JSON — objects, arrays, strings, numbers, booleans, null — just with less punctuation. It's a lossless, drop-in re-encoding: anything you can write in JSON, you can write in TOON, and vice versa. Full spec: https://github.com/toon-format/spec/blob/main/SPEC.md

## The four shapes

**Scalar field** — same as YAML:
```
name: Alice
age: 30
active: true
notes: null
```

**Nested object** — indent 2 spaces, no braces:
```
context:
  task: Our favorite hikes together
  location: Boulder
```

**Array of primitives** — declare the length, then comma-separate inline:
```
friends[3]: ana,luis,sam
```
The `[3]` isn't decorative — it lets the receiving model verify nothing got truncated, which plain CSV/JSON can't do implicitly.

**Array of uniform objects (the big win)** — declare length and field names once, then one row per line, CSV-style:
```
hikes[3]{id,name,distanceKm,companion}:
  1,Blue Lake Trail,7.5,ana
  2,Ridge Overlook,9.2,luis
  3,Wildflower Loop,5.1,sam
```
This is where TOON earns its keep: field names are written once instead of once per object (which is what makes JSON so token-heavy for arrays), while the `[N]{fields}` header still gives the model an explicit schema to validate rows against — unlike bare CSV.

## Quoting

Only quote a value when it needs it: if it contains the delimiter, a colon-space, a `{`/`}`/`[`/`]`, a literal double quote, a newline, or leading/trailing whitespace, or if it's the empty string. Otherwise leave it bare — that's most of the token savings. When in doubt, run it through the script rather than hand-quoting; delimiter/escaping edge cases are exactly what the official encoder gets right and hand-encoding gets wrong.

## Delimiter choice

Default delimiter is a comma. If a dataset's own values are comma-heavy (e.g. free-text descriptions), pass a different delimiter (tab is the common choice — pass `--delimiter tab` to the CLI) rather than fighting with quoting every row.

## Is this data actually "tabular eligible"? (check before converting)

TOON's savings scale with how much of the data is uniform arrays of objects with primitive-only values. Before encoding a chunk, ask:

1. Is it an array (not a single object)?
2. Do all items in the array have the *same* set of keys?
3. Are all the values in each item primitives (no nested objects/arrays inside a row)?

**All three yes** → tabular format, big savings (often 30-60% fewer tokens than pretty JSON). This is the common shape for: file lists, test case tables, config rows, sample records, API response arrays, CSV-like data someone pasted as JSON.

**Any no** → still encode as TOON if you want (nested objects and non-uniform arrays are still valid, still somewhat more compact than JSON), but expect modest or even negative savings versus compact JSON. For a single deeply-nested object, compact JSON is often *smaller* than TOON — don't force it just because the skill is called toon. Say so and leave it as JSON.

## Worked example: what to actually do with a coding-agent prompt

Given a prompt fragment like:

```
Here are the files that need updating, with what to change in each:
- src/auth/login.ts: add rate limiting to the login handler
- src/auth/session.ts: extend session TTL to 24h
- src/db/schema.sql: add a `last_login_at` column to users
```

This is a uniform array of `{file, change}` pairs in disguise. Convert conceptually to JSON:
```json
{"changes":[{"file":"src/auth/login.ts","change":"add rate limiting to the login handler"},{"file":"src/auth/session.ts","change":"extend session TTL to 24h"},{"file":"src/db/schema.sql","change":"add a last_login_at column to users"}]}
```
Then to TOON:
```
changes[3]{file,change}:
  src/auth/login.ts,add rate limiting to the login handler
  src/auth/session.ts,extend session TTL to 24h
  src/db/schema.sql,"add a last_login_at column to users"
```
(Last row is quoted because the value contains a backtick-adjacent column name with no comma issue here, actually not required — quote only if a comma/colon appears. Run through the script to be sure rather than eyeballing every row by hand.)

## Showing TOON to a model

Wrap TOON blocks in ` ```toon ` fences. Models generally infer the format correctly from the `[N]{fields}:` header the first time they see it — you usually don't need to explain the format in prose before the block, just show it.
