# delete_null_memory_tags.py  (PLCHelper TASK_016)
# Ignition 8.3 Designer Script Console script (Jython 2.7).
# Lists, and in DELETE mode deletes, memory tags whose value is null
# in one tag folder and its sub-folders. Folders are never deleted.
# UDT instances and UDT definitions are skipped and never entered.

# ---------------- SETTINGS (edit these) ----------------
PROVIDER = "default"     # tag provider name, without brackets
FOLDER = ""              # folder under the provider, e.g. "SomeFolder" or "Parent/Child"
MODE = "DRY_RUN"         # "DRY_RUN" = list only.  "DELETE" = delete the listed tags.
OUTPUT_FILE = ""         # optional: full path of a text file for the selected-tag list
# --------------------------------------------------------

import io

READ_BATCH = 500


def say(text):
    print(text)


def node_type(node):
    return str(node["tagType"]).lower()


def read_values(paths):
    # One QualifiedValue per path, read in batches.
    out = []
    for i in range(0, len(paths), READ_BATCH):
        out.extend(system.tag.readBlocking(paths[i:i + READ_BATCH]))
    return out


def walk(path, atomics, skipped, counts):
    # Browse one level at a time; descend into folders only.
    for node in system.tag.browse(path, {}).getResults():
        full = str(node["fullPath"])
        kind = node_type(node)
        if kind == "folder":
            counts["folders"] += 1
            walk(full, atomics, skipped, counts)
        elif kind == "atomictag":
            counts["scanned"] += 1
            source = str(node["valueSource"]).lower()
            if source == "memory":
                atomics.append(full)
            else:
                skipped.append((full, "not a memory tag (valueSource %s)" % source))
        elif kind == "udtinstance":
            counts["scanned"] += 1
            skipped.append((full, "UDT instance (not entered)"))
        elif kind == "udttype":
            counts["scanned"] += 1
            skipped.append((full, "UDT definition (not entered)"))
        else:
            counts["scanned"] += 1
            skipped.append((full, "other node type %s" % kind))


def main():
    folder = FOLDER.strip().strip("/").strip()
    provider = PROVIDER.strip()

    say("=== delete_null_memory_tags ===")
    say("PROVIDER    = %s" % provider)
    say("FOLDER      = %s" % folder)
    say("MODE        = %s" % MODE)
    say("OUTPUT_FILE = %s" % (OUTPUT_FILE or "(none)"))

    # ---- refuse unsafe settings ----
    if MODE not in ("DRY_RUN", "DELETE"):
        say('REFUSED: MODE must be exactly "DRY_RUN" or "DELETE".')
        return
    if not provider or "[" in provider or "]" in provider:
        say("REFUSED: PROVIDER must be a provider name without brackets.")
        return
    if provider.lower() == "system":
        say("REFUSED: the System provider holds system tags; never touched.")
        return
    if not folder:
        say("REFUSED: FOLDER is empty, which would mean the whole provider.")
        return
    if "[" in folder or "]" in folder:
        say("REFUSED: put the provider in PROVIDER, not in FOLDER.")
        return

    dry = (MODE == "DRY_RUN")
    if dry:
        say("DRY RUN - nothing deleted")

    # ---- the start point must be a real folder ----
    root = "[%s]%s" % (provider, folder)
    if "/" in folder:
        parent = "[%s]%s" % (provider, folder.rsplit("/", 1)[0])
        leaf = folder.rsplit("/", 1)[1]
    else:
        parent = "[%s]" % provider
        leaf = folder
    found = [n for n in system.tag.browse(parent, {"name": leaf}).getResults()
             if str(n["name"]) == leaf]
    if not found:
        say("REFUSED: folder %s was not found." % root)
        return
    if node_type(found[0]) != "folder":
        say("REFUSED: %s is a %s, not a folder." % (root, found[0]["tagType"]))
        return

    # ---- walk the folder ----
    atomics = []
    skipped = []
    counts = {"folders": 0, "scanned": 0}
    walk(root, atomics, skipped, counts)

    # ---- read value and readOnly of every memory tag ----
    selected = []
    kept_nonnull = []
    if atomics:
        values = read_values(atomics)
        ro_flags = read_values([p + ".readOnly" for p in atomics])
        for i in range(len(atomics)):
            path = atomics[i]
            qv = values[i]
            ro = ro_flags[i]
            if not qv.quality.isGood():
                note = "null value" if qv.value is None else "has a value"
                skipped.append((path, "value quality not Good (%s), %s" % (qv.quality, note)))
            elif not ro.quality.isGood():
                skipped.append((path, "readOnly property not readable (%s)" % ro.quality))
            elif ro.value:
                skipped.append((path, "read-only tag"))
            elif qv.value is None:
                selected.append(path)
            else:
                kept_nonnull.append(path)

    selected.sort()
    kept_nonnull.sort()
    skipped.sort()

    # ---- report ----
    say("")
    say("--- Selected: null-value memory tags (%d) ---" % len(selected))
    for p in selected:
        say(p)

    say("")
    say("--- Skipped (kept): memory tags with a value (%d) ---" % len(kept_nonnull))
    for p in kept_nonnull:
        say(p)

    say("")
    say("--- Skipped (other) (%d) ---" % len(skipped))
    for p, why in skipped:
        say("%s  <- %s" % (p, why))

    reasons = {}
    for p, why in skipped:
        key = why.split(" (")[0]
        reasons[key] = reasons.get(key, 0) + 1

    say("")
    say("--- Counts ---")
    say("Sub-folders walked        : %d" % counts["folders"])
    say("Tags scanned              : %d" % counts["scanned"])
    say("Memory tags found         : %d" % len(atomics))
    say("Selected (null memory)    : %d" % len(selected))
    say("Skipped non-null memory   : %d" % len(kept_nonnull))
    say("Skipped other             : %d" % len(skipped))
    for key in sorted(reasons):
        say("    %-40s %d" % (key, reasons[key]))

    # ---- optional file ----
    if OUTPUT_FILE.strip():
        f = io.open(OUTPUT_FILE.strip(), "w", encoding="utf-8")
        try:
            for p in selected:
                f.write(unicode(p) + u"\n")
        finally:
            f.close()
        say("")
        say("Selected-tag list written to %s" % OUTPUT_FILE.strip())

    # ---- delete ----
    say("")
    if dry:
        say("DRY RUN - nothing deleted")
        return
    if not selected:
        say("DELETE mode: nothing selected, nothing deleted.")
        return

    say("DELETE mode: deleting the %d tags listed above..." % len(selected))
    results = system.tag.deleteTags(selected)
    failures = []
    for i in range(len(selected)):
        if not results[i].isGood():
            failures.append((selected[i], results[i]))
    say("Deleted OK : %d" % (len(selected) - len(failures)))
    say("Failed     : %d" % len(failures))
    for p, q in failures:
        say("FAILED %s  <- %s" % (p, q))


main()
