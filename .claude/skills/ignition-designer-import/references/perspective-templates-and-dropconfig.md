# Reference: Perspective view backup, dropConfig drag-and-drop, and reusable templates

Purpose: full detail behind the "Perspective: export first" and "Perspective: templates, dropConfig and indirect bindings" rules in SKILL.md (sources, the binding syntax, gotchas, open questions).
Moved from SKILL.md on 2026-12-13; wording preserved.

Cross-file pointers: the "UDT pre-flight export further down ('Replacing a UDT definition that already has instances')" in the first section now lives in `references/udt-import-replace-and-overrides.md`, section "Replacing a UDT definition that already has instances", paragraph "Pre-flight, every time". Every other "above" / "below" in this file points within this file. The original text below is unchanged.

---

## Perspective — export the view before editing it (note, added 2026-09-30)

**Note, not a rule:** before editing a Perspective view in Designer,
export the view first as a backup. Same reasoning as the UDT pre-flight
export further down ("Replacing a UDT definition that already has
instances"): an edit can take out more than you meant it to, and the
export is how you get the view back.

Why this is written down: on 2026-09-11, deleting one view parameter
(`Fault`) also deleted `Tag_Path`. Doug had exported the view before
starting, and that export let him restore it.

## Perspective — drag-and-drop UDT-to-template binding, and how to parameterize a reusable template (verified 2026-09-11)

Scope: **Perspective only.** None of this applies to Vision, and the
differences from Vision are the whole point of the section. Verified
against the official Inductive Automation [Drop
Configuration](https://www.docs.inductiveautomation.com/docs/8.3/ignition-modules/perspective/working-with-perspective-components/bindings-in-perspective/tag-bindings-in-perspective/drop-configuration)
page on **both 8.1 and 8.3** (same mechanism, same property names, no
version difference found), the [Tag Bindings in
Perspective](https://www.docs.inductiveautomation.com/docs/8.3/ignition-modules/perspective/working-with-perspective-components/bindings-in-perspective/tag-bindings-in-perspective)
and [Binding Property Path
Reference](https://www.docs.inductiveautomation.com/docs/8.3/ignition-modules/perspective/working-with-perspective-components/bindings-in-perspective/binding-property-path-reference)
pages, the Inductive University 8.3 lesson *UDTs and Template Views*, and
Inductive Automation forum threads for the gotchas.

### Yes, the drag-and-drop exists — it is called `dropConfig`

Perspective does have a direct analog of Vision's "drag a UDT instance
onto a template." It is **not automatic** — it only works on views that
have been explicitly set up for it. The setup lives on the **view's own
`dropConfig` property** (a root-level property of the View object, next to
`params`, not on any component).

`dropConfig` has two sub-arrays:

- **`udts`** — associate this view with one or more UDT *definitions*
- **`dataTypes`** — associate this view with a raw tag data type (Int4,
  Float8, etc.)

Each entry carries three fields:

| Field | Meaning |
|---|---|
| `type` | the UDT definition this view accepts (in the `udts` array) |
| `param` | the name of a **view parameter on this same view** that receives the dropped tag |
| `action` | `bind` or `path` — what the parameter receives |

**`action` is the decision that matters:**

- **`path`** — populates the parameter with the **tag path as a string**.
  This is the `Tag_Path`-parameter pattern, and it is the one to use for a
  reusable equipment template driven by indirect bindings.
- **`bind`** — creates an actual **tag binding** between the view parameter
  and the dropped tag. If the parameter is typed as an **Object** whose
  keys exactly match the UDT's member names, the drop exposes each member's
  value on the matching key.

**What the drop actually does at design time:** drop a configured UDT
instance from the Tag Browser onto a view in the Designer and a popup
lists every view whose `dropConfig` matches that UDT; pick one and Ignition
creates an **Embedded View instance** with `param` already populated.

⚠️ **What it does NOT do — read this before assuming it fixes anything.**
The drop populates **exactly the one parameter named in `param`.** It does
not create, audit, repair, or even look at the bindings *inside* the view.
Every internal binding is authored once on the view definition and is
shared by all instances. A binding inside the view that points at a
hardcoded tag path stays hardcoded no matter how the instance was created.
So drag-and-drop is a convenience for *instantiating* a correct template —
it is **not** a safety net against a badly-parameterized one.

The docs describe the drop as *creating* an embedded view instance. They
do **not** state whether dropping onto an already-placed embedded view
re-points its parameter, and no forum thread was found that settles it —
**unverified, do not assume either way.**

### How to actually build the reusable template

The approach with the strongest support — IA's own docs for indirect
bindings, and the consistent recommendation on the forum — is the
**tag-path-parameter** pattern:

1. On the template view, add **one** view parameter, e.g. `Tag_Path`,
   typed **string**. This is the only per-instance input.
2. Bind **every** internal component property with an **Indirect Tag
   Binding** whose path is built from that parameter plus the member name.
   No component gets its own tag path.
3. Set `dropConfig.udts[0]` to `{ type: <the UDT>, param: "Tag_Path",
   action: "path" }` so a drag-and-drop fills `Tag_Path` and nothing else.

Note that Inductive University's 8.3 lesson demonstrates the *other*
option — a **UDT-typed Object parameter** with `action: "bind"`, with
components bound to `view.params.<param>.<memberName>`. That is
documented and works, and it has the advantage of one subscription instead
of many. The forum's countervailing argument, from long-time community
contributors (community opinion, **not** an IA staff position): a tag-path
parameter decouples the template from the UDT *type*, so one template
serves any UDT that happens to carry the member names it needs, and it
sidesteps the inheritance limitation below. Both are legitimate; pick one
per template and do not mix them.

### ⚠️ Perspective's indirect binding syntax is NOT Vision's

This is the single most likely thing to trip up someone coming from
Vision. In Vision you type a property reference inline into the tag path.
**Perspective does not work that way.**

Perspective's Indirect Tag Binding uses **numbered placeholders**. The
docs' own worked example:

- Direct path:   `[default]Motors/Motor 1/Amps`
- Indirect path: `[default]Motors/Motor {1}/Amps`

The docs state the parameters "are numbered starting at one, and denoted
by braces." Each numbered placeholder is then pointed at a property or
view parameter in the binding editor's own reference list — you pick the
source there, you do not type it into the path. Indirect Tag bindings also
have a **Bidirectional** checkbox for write-back.

Whether the longhand `{view.params.Tag_Path}` form can be typed directly
into the *indirect tag path field* was **not verified** — do not rely on
it. Use the documented numbered form.

The `{view.params.X}` form **is** documented for **property and expression
bindings**. The Binding Property Path Reference page gives the property
path vocabulary verbatim: `view.params.paramName`, `this.meta.name`,
`parent.props.complex.foo`, relative `../ButtonB.position.x` and
`../../LabelA.position.x`, absolute `/root/LabelA.position.x`, and array
indexing `/root/LabelA.props.complex.bar[5]`. Hard constraint from that
same page: **"Only properties on components in the same view are eligible
to be used in this way"** — cross-view sharing goes through session
custom properties.

### The bug class this prevents — and the one it doesn't

**It does not prevent a wrong internal binding.** If a property inside the
template carries a hardcoded tag path pointing at some *other* equipment
instance, that is a defect in the **view definition**, and `dropConfig`
never touches it. Every instance of that view inherits the same wrong
binding. This is easy to create (copy a binding from a working component,
forget to re-parameterize it) and easy to miss (the value populates and
looks plausible — it is just the wrong machine's data).

**The real diagnostic tell, and it is worth knowing:** a Perspective
view's internal bindings are part of the view definition and **cannot vary
per instance.** So if only *one* piece of equipment on a screen shows a
stray hardcoded path while its siblings are correct, those are almost
certainly **copy-pasted containers, not instances of one embedded view** —
which is the actual root problem, and no amount of drag-and-drop fixes it.
(This inference follows from the documented per-view binding model; it is
not a quoted doc statement.)

The audit that catches this class of bug: search the view JSON for any tag
path that does **not** derive from the template's parameter. In a
correctly-built template, the equipment identifier appears **exactly
once** — in the parameter — and nowhere else.

### Gotchas — flagged by confidence level

- **Inherited / child UDT instances are not recognized by `dropConfig`.**
  Dropping an instance of a UDT that *inherits* from the configured parent
  type reportedly finds no associated views, where Vision handles the
  inheritance. Forum-reported, **no IA staff acknowledgment, no version
  numbers, no ticket ID** — treat as community-grade and verify on the
  actual gateway before designing around it.
- **`udts` and `dataTypes` configured together on one view**: forum report
  that the UDT half works while the data-type half comes back blank.
  Community-grade, unconfirmed, no version given.
- **Spaces in UDT member names reportedly break tag-drop bindings.** Seen
  only in a secondary search summary, **not confirmed against a primary
  source** — recorded as a thing to watch for, not as established fact.
  Avoiding spaces in member names is cheap insurance regardless.

### What remains genuinely unresolved

Do not paper over these if they come up:

1. Whether dropping onto an **existing** embedded view re-points its
   parameter, or always creates a new instance.
2. Whether `{view.params.X}` is accepted verbatim in the **indirect tag
   path** field (as opposed to expression/property bindings, where it is
   documented).
3. The inheritance, combined-config, and member-name-space gotchas above —
   all community-grade, none version-pinned.

No behavioral difference between **8.1 and 8.3** was found for any part of
`dropConfig` or indirect tag bindings. Both versions' pages were fetched
and compared directly; the property names, the `udts`/`dataTypes` split,
and the `bind`/`path` actions are identical.
