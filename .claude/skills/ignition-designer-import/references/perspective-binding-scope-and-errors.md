# Reference: Perspective binding scope (view vs root, Embedded View) and the 770/777 errors

Purpose: full detail behind the "Perspective: view vs root" and "Perspective: Embedded View scope, errors and the tooltip convention" rules in SKILL.md (staff quotes, syntax tables, worked examples, failure chain, diagnostic checklists).
Moved from SKILL.md on 2026-12-13; wording preserved.

Cross-file pointers: every "above" / "earlier section" in this file points within this file. Note for orientation only: the subsections "Why the error message is so unhelpful — the actual failure chain" and "Other causes of a bare `Error_ExpressionEval`" sit at the end of the Embedded View section (as in the original), although their examples continue the `view.custom.AnyFault` worked example from the first section; the "earlier section" mentioned under "Confirmed triggers for 777" refers to that failure-chain material. The original text below is unchanged.

---

## Perspective — `view` vs. `root` are different objects; sharing one computed value across a view (verified 2026-09-11)

**The single highest-value fact in this section:** in Perspective, the
**View** and the **`root` container** are two *different objects*, and
**each has its own separate `custom` category.** A custom property added
to `root` is **not** reachable as `{view.custom.X}`, and vice versa.
Getting this backwards produces a bare `Error_ExpressionEval` with no
detail in the Designer's binding preview — the single most misleading
symptom in this whole area.

Carl Gould (Inductive Automation) states it directly on the forum: the
root container *"is actually the top of the component hierarchy"* while
*"the view is sort of special and not actually a component."* The docs
say the same structurally: *"Each view contains exactly one root level
container."* The View **contains** root; it is not root.

### The reference syntax, by where the property actually lives

| Property lives on | Reference it from a nested component as |
|---|---|
| The **View** (`params` category) | `{view.params.MyParam}` |
| The **View** (`custom` category) | `{view.custom.MyProp}` |
| The **`root` container** (`custom` category) | `{/root.custom.MyProp}` |
| A named child component | `{/root/Flex_0/Pump.custom.MyProp}` |

Note the shape of the root case: **`/root.custom.X`** — leading slash,
and **no second slash** before `custom`. `/root/custom.X` is wrong;
`custom` is a property category on root, not a child component. The
leading `/` is documented as an absolute path — *"a path that starts at
the top of the view hierarchy and is not relative to where the binding is
being configured."*

Forum confirmation for the root case, from a thread IA staff participated
in: *"the only way to reach properties on the root is to use an Absolute
path `/root.custom.prop1`."*

**The grammar in one sentence** — Carl Gould's own framing: *"the syntax
was `{../locate/the/component DOT scope DOT property path}`."* So
**slashes locate the component; the first dot switches into the property
namespace.** Everything before the first dot is a component path,
everything after is `scope.property`. That single rule predicts every
valid and invalid form below.

Invalid forms, each confirmed broken:

| Wrong | Why |
|---|---|
| `{parent.parent.parent.meta.name}` | Dotted `parent` chaining isn't supported — use `../../../Name.…` |
| `{parent/Container/Comp.custom.X}` | Can't mix a shortcut keyword with further slashes; use a full absolute path |
| `{../../custom.X}` | `custom` would parse as a *component name*. Name the container: `{../../Name.custom.X}` |
| `{/root/custom.X}` | Same mistake with a slash — `custom` is a category on root, not a child |

Carl Gould's rationale for the restriction: *"We didn't want to overload
the use of dot-dereferencing because that would have led to confusing and
in some cases non-deterministic path parsing."*

⚠️ **Component names containing spaces or dashes break path resolution.**
If a container is named `Fault Panel`, references through it fail. Keep
component names identifier-safe (`Fault_Panel`) in any view whose
components reference each other.

⚠️ **Never bind `meta.name` on a component that appears in another
binding's path.** Bindings routed through it fail to resolve at session
startup and return null — and the failure is Designer-invisible: it
previews fine, then breaks in a real session, and re-saving the binding
appears to fix it but does not persist.

### Diagnosing this in 10 seconds

Two reliable checks when a cross-component property reference errors:

1. **In the Designer's Project Browser**, click the **view node** (the
   top entry, named after the view) and read the Property Editor, then
   click the **`root`** node beneath it and read it again. They are two
   different property sets. Whichever one actually lists your property
   dictates the syntax per the table above.
2. **In the exported `view.json`**, a *View* custom property sits at the
   **top level**, as a sibling of `params` and `root`; a *root* custom
   property sits **inside** the `root` object:

```jsonc
{
  "custom": { "AnyFault": false },   // <-- VIEW custom  -> {view.custom.AnyFault}
  "params": { "Tag_Path": "" },
  "root": {
    "custom": { "AnyFault": false }, // <-- ROOT custom  -> {/root.custom.AnyFault}
    "type": "ia.container.flex"
  }
}
```

### Recommended pattern for "one computed boolean, whole view"

Put it on the **View's** `custom` category, not root's, and reference it
as `{view.custom.X}`. The docs endorse exactly this: *"Custom properties
can be defined for views. They act just like custom properties of a
component and are internal to the view, so they can be referenced by all
child components and containers in that view."*

**This is also the explicit Inductive Automation staff recommendation**,
from two of them independently. Cody Mallonee: *"I always put my
view-wide custom properties on the view node... Placing a custom property
on the root node sort of implies that only the root would use that
property. I've always considered properties on the View node to be
available for use throughout the View."* Paul Griffith: *"Having them on
the view itself makes it slightly easier to reference from scripting
(`self.view.custom.someProperty`) and, in my opinion, slightly easier to
reason about. Performance wise, there shouldn't be any difference."*

Practical reasons to prefer it over root:

- It survives someone restructuring or renaming containers under root.
- It reads identically to `view.params.*`, which is already the
  established idiom in a parameterized equipment template.
- Scripting access is shorter: `self.view.custom.X`.

Escalate to **`session.custom.X`** only when the value must be shared
across *multiple pages* — that is its documented purpose, and it also has
the property that a binding referencing it can be copy-pasted onto any
component in any view without faulting.

The counter-argument for root, which IA staff acknowledged as valid: a
view's **message handlers and custom methods must live on root anyway**,
so a shop that keeps all view-level machinery together has a consistent
reason to put custom props there too. Either is defensible — just be
consistent within a project.

Root-custom + `{/root.custom.X}` is equally *valid* and is the right
choice when you don't want to re-author an existing binding — just be
deliberate about which one you picked, and don't mix the two spellings
for the same value.

### Worked example — the aggregate-fault pump template

Aggregate several alarm members into one boolean on the **View's**
`custom.AnyFault`, via an Expression binding:

```
tag(Concat({view.params.Tag_Path},"/FAIL_alm")) ||
tag(Concat({view.params.Tag_Path},"/DriveFault_alm")) ||
tag(Concat({view.params.Tag_Path},"/CURRENT_HiAlm"))
```

Then, on any nested component however deep — e.g.
`root > FlexContainer > FlexContainer_0 > Pump` (`ia.symbol.pump`), on
`props.state`:

```
if({view.custom.AnyFault},"faulted",
   if(tag(Concat({view.params.Tag_Path},"/Running_hwdi")),"running","stopped"))
```

This is a **chained binding** (a binding whose expression references a
property that is itself bound). That is supported and normal in
Perspective — a working `if({view.params.Fault},…)` binding is the same
shape. Chaining is *not* the cause when this errors; a wrong scope
keyword almost always is.

### Evaluation order IS real — but it causes flicker, not a hard error

Worth knowing so it can be ruled *out* rather than chased. Perspective
does **not** delay a binding until the properties it references have
settled: a chained binding re-evaluates each time a dependency resolves.
Cody Mallonee (Inductive Automation): *"As of this time there is no way
to really delay the binding evaluation process, nor the appearance of
components which are waiting for bindings to evaluate."* The reported
symptom is a component visibly **flickering** through intermediate
values on view open, plus a named query firing several times in under a
second — **not** a persistent error.

The distinction is the diagnostic: **a binding error that sits there
steadily in the Designer's preview panel is a path/syntax problem, not a
timing problem.** Timing artifacts are transient and settle on their own.

Mitigation, if genuine flicker is the issue: **8.1.21 added a "wait on
all" option to Expression *Structure* bindings**, which holds evaluation
until every referenced binding has resolved. That is a different binding
type from a plain Expression binding — reach for it only for the flicker
case, never to fix an unresolvable path.

## Perspective — binding scope on an Embedded View component, and the tag-path-in-tooltip convention (verified 2026-09-11)

**The rule, in one sentence: `view.` always means the view the bound
component physically sits in — never the view it embeds.** A binding
configured **on** an Embedded View component is a binding on a component
of the **parent** screen, so its `view.` scope is the parent's. It does
not reach into the child view at all.

Official confirmation, from the Property Bindings page: *"You cannot have
a binding refer to a property in another view instance even view
instances that may be embedded in a view. The only way to pass a property
across views is by passing a view parameter into an embedded view."* The
Binding Property Path Reference page reinforces it twice — it defines
`view` as the *"Containing view object"* and states the hard constraint
*"Only properties on components in the same view are eligible to be used
in this way."*

So on a `BOP` screen holding an embedded `Pump_UDTVARSPD_AOI_small`
instance named `RB010A_0`, a binding on `RB010A_0` written as
`{view.params.Tag_Path}` asks **`BOP`** for a `Tag_Path` parameter. If
`BOP` has none, it resolves to nothing. This is a **different failure
from the `view.custom` / `/root.custom` mix-up above** — that one is
wrong-object-within-one-view; this one is wrong-view entirely.

### Referencing an embedded view instance's own parameter, from that same component

The Embedded View component stores the parameters it passes down in its
own `props.params` object. Docs, verbatim: *"`params` — Parameters for
the view. If passing parameters into the embedded view, the names here
must match the parameters on that view."* That object is an ordinary
component property, so it is reachable by the normal self-reference
keyword `this`.

| Where the binding is configured | Correct reference to `Tag_Path` |
|---|---|
| **Inside** the template, on any of its own child components | `{view.params.Tag_Path}` |
| **On** the Embedded View component itself, from the parent screen | `{this.props.params.Tag_Path}` |
| On a *sibling* component next to the embedded instance | `{../RB010A_0.props.params.Tag_Path}` |

`this` is documented on the path-reference page with the example
`this.meta.name`, and the general grammar is *"like a file system path to
get to the component combined with a dot-referenced object path to get to
the property."* `props.params.Tag_Path` is exactly that dot-referenced
half.

**There is no `view.`-style shortcut that reads down into an embedded
child's params.** Parameters flow **parent → child only**. If the parent
screen needs the value for its own purposes, the parent must own it
(bind the instance's `props.params.Tag_Path` *from* a parent-side
property, rather than trying to read it back out).

### ⚠️ Braces are expression syntax, not path syntax

**Curly braces belong to the expression language.** In an **Expression**
binding you write `{this.props.params.Tag_Path}`. In a **Property**
binding's path field you write the bare path —
`this.props.params.Tag_Path` — with **no braces at all**. Every example
on the Binding Property Path Reference page is written bare
(`view.params.paramName`, `this.meta.name`, `../ButtonB.position.x`,
`/root/LabelA.position.x`); the braces only ever appear wrapped around
those same paths inside expressions.

Typing `{view.params.Tag_Path}` **into a Property binding** therefore
makes `{` and `}` literal characters of the path, which the path parser
cannot accept — and that is a **parse** failure, which is precisely what
`Error_InvalidPathSyntax` reports. Suspect this first whenever a binding
that "looks right" returns `Error_InvalidPathSyntax`: check the binding
**type** before you doubt the path.

### `Error_InvalidPathSyntax` vs `Error_ExpressionEval` — the distinction that identifies the bug

Both are quality codes in the 768–1023 Error band, and they mean
genuinely different things:

| Code | Official definition | What it actually tells you |
|---|---|---|
| `Error_InvalidPathSyntax` (777) | *"A path (i.e., Tag path, property path, etc.,) was not able to be parsed because the syntax is invalid."* | The path **string itself is malformed** — it never got as far as looking anything up |
| `Error_ExpressionEval` (770) | *"The source expression was unable to be executed."* | The path parsed **fine**, resolved to **null**, and a downstream function (typically `if()`) rejected the null |

**The load-bearing consequence: a syntactically valid path pointing at
something that does not exist does NOT give 777.** It returns `null`
quietly. So `Error_InvalidPathSyntax` is *not* evidence that a property
is missing — it is evidence the path text is unparseable.

Confirmed triggers for 777:

1. **Braces in a Property binding path field** (see above).
2. **Illegal characters in a component or key name inside the path.**
   Historically hyphens (BUG-16270, fixed in the 8.0.3 nightly of
   2019-07-15; users report it resurfacing around 8.1.7). Paul Turmel's
   framing of the boundary is the durable rule: *"I would not expect
   hyphens to be allowed. Nor any other math operator…that wouldn't be
   permitted in a javascript identifier."* Spaces, periods and brackets
   in key names are blocked by Designer validation for the same reason.
   **Practical convention: name components like JavaScript identifiers**
   — letters, digits, underscore. `RB010A_0` is safe; `RB010A-0` is not.
3. **A path assembled at runtime that comes out malformed.** A property
   reference that resolves to `null` and is then concatenated into a path
   string produces garbage that the consuming function rejects. Paul
   Griffith's forum diagnosis of `property({view.custom.test}+"1")` is the
   canonical example — the braces evaluated to `null` first, and the
   `null`-plus-`"1"` string was never a legal path. Same mechanism applies
   to indirect tag bindings whose indirection reference has not resolved.

Note the tidy symmetry with the earlier section: mechanism 3 is how a
**null** becomes a **777** instead of a **770** — the null has to be
spliced into a *path* rather than fed to `if()`.

### The convention: tag path in the tooltip as a self-check

Doug's standing pattern for every equipment template — surface the tag
path the instance is actually bound to in its own tooltip, so a
mis-parameterized instance is visible on hover instead of silently
showing stale or wrong data. **The two placements need different syntax;
they are not interchangeable.**

**(a) Inside the template**, on any child component (the pump symbol, the
status label, the container) — Expression binding on `meta.tooltip.text`:

```
{view.params.Tag_Path}
```

Already proven working on the Blue Sky pump template. Also enable
`meta.tooltip.enabled`; `text` alone does nothing if the tooltip is off.

**(b) On the Embedded View component**, from the parent screen —
Expression binding on `meta.tooltip.text`:

```
{this.props.params.Tag_Path}
```

Prefer **(a)**. It lives in the template, so every instance inherits it
with zero per-instance work — which is the whole point of a template, and
it is also the placement that survives `dropConfig` instantiation without
anyone remembering to add anything. Use **(b)** only when the hover
target genuinely needs to be the outer wrapper (e.g. the child view has
no hoverable area of its own, or the parent screen adds its own chrome
around it).

A more useful variant for (a), which labels the value and survives a null
during load:

```
"Tag: " + coalesce({view.params.Tag_Path}, "UNBOUND")
```

`"UNBOUND"` appearing on a live screen is itself the alarm — it means the
instance was placed without its parameter being set.

### Diagnostic checklist when a tooltip binding on an embedded instance errors

1. **Check the binding type first.** Property binding → bare path.
   Expression binding → braces. A brace/type mismatch is the most likely
   cause of a `Error_InvalidPathSyntax` specifically.
2. **Confirm the component is actually an Embedded View.** Only the
   Embedded View component (`Perspective - Embedded View`) has
   `props.params`. A **Flex Container** does not — `this.props.params.X`
   on a plain container is a path to a property that does not exist and
   will return null, not a path error. In the Designer, select the
   component and look for `props.path` + `props.params` in the Property
   Editor; in an exported `view.json`, check the component's `type`.
3. **Use the binding editor's property-picker button** rather than
   hand-typing. It generates the reference from the real tree, with the
   right braces-or-not for the binding type you chose.
4. **Verify component names are JavaScript-identifier-safe** anywhere in
   the path — no hyphens, spaces, or dots.

### Ruled out, so it is not chased again

`[IGN-17677] View with binding - tooltip incorrect` (forum, Aug 2026)
sounds relevant and is **not**. It is a cosmetic Designer bug: the
**Project Browser's** hover tooltip renders wrong text for a bound custom
property placed on the **view node**, because that tooltip uses *"a
translation bundle key that only exists if you have Vision installed."*
It has nothing to do with a component's runtime `meta.tooltip.text`.

### Version note

No 8.1 → 8.3 difference was found. The Embedded View `params` property,
the path grammar (`this` / `parent` / `view` / `../` / `/root`), the
cross-view restriction, and quality codes 770 and 777 are identical on
both versions' pages.

### Why the error message is so unhelpful — the actual failure chain

Worth understanding, because it explains why the Designer shows a generic
error instead of "no such property":

1. A **syntactically valid** property path that resolves to nothing does
   **not** raise a path error — it quietly returns **`null`**. (A
   *malformed* path is different: that gives `Error_InvalidPathSyntax`.)
2. That `null` is then handed to `if()` as its first argument.
3. **`if()` rejects a null condition** — the underlying error string is
   `Error_ExpressionEval('If function got a null first argument')`.

So the error names the *downstream* function, not the upstream bad path.
**The reported error is one step removed from the actual cause.** Corollary
worth internalizing: `Error_ExpressionEval` on an `if()` should be read as
*"something inside me is null,"* and the first suspect is a property
reference that isn't resolving.

This also means the **same** error appears for an entirely different
reason: `tag()` on a subscription that has not delivered its first value
yet returns null on startup, which `if()` rejects identically.

**Defensive hardening — cheap, and worth doing regardless:**

```
if(coalesce({view.custom.AnyFault}, false),"faulted",
   if(coalesce(tag(Concat({view.params.Tag_Path},"/Running_hwdi")), false),
      "running","stopped"))
```

`coalesce(x, false)` guarantees `if()` always receives a real Boolean, so
a transient startup null degrades to "not faulted" instead of erroring the
whole binding. **But note:** `coalesce` also *masks* a genuinely wrong
path — it will silently read as `false` forever. Fix the path first,
confirm it previews correctly, and only then wrap it.

### Other causes of a bare `Error_ExpressionEval`

Ranked by how often they're the real culprit here:

1. **Wrong scope keyword / unresolvable property path** — by far the most
   common, and the one with the least helpful error text.
2. **A typo or case mismatch in the property name.** These paths are
   case-sensitive; `anyFault` ≠ `AnyFault`.
3. **`tag()` pointing at a path that doesn't resolve** — usually because
   the parameter feeding `Concat()` is empty at design time, or a member
   name is misspelled. Test by previewing just the
   `tag(Concat(...))` fragment alone.
4. **Type mismatch in `if()`** — a referenced property holding an
   Object/Dataset or `null` where a Boolean is expected.

**Free reliability win:** never hand-type these paths. The expression
binding editor has a **property-picker button** that inserts a
syntactically correct reference at the cursor, generated from the actual
view tree. It gets the `view.` vs `/root.` distinction right every time.

**8.1 vs 8.3:** no behavioral difference found. The View property
categories (`props`/`params`/`custom`), the one-root-container rule, and
the absolute-path operator are documented identically on both.
