---
name: sort-alphalist
description: Use when the user pastes a list wrapped in <alphalist>...</alphalist> tags. Sorts only the content between the tags in ascending alphabetical order, keeps the original format, and outputs the result in a code block including the <alphalist> and </alphalist> tags.
version: 1.0.2
license: MIT
---

# sort-alphalist

When the user's message contains a list wrapped in `<alphalist>` and
`</alphalist>` tags, sort the content between the tags in ascending
alphabetical order and output the result in a code block.

## Rules

1. **Scope**: Only the content between `<alphalist>` and `</alphalist>`
   is sorted. The `<alphalist>` and `</alphalist>` tags are kept in
   the output, exactly as pasted, wrapping the sorted content.
   If the message contains multiple `<alphalist>` blocks, sort each
   one separately and output each in its own code block, in order.
2. **Order**: Ascending alphabetical order, case-insensitive
   (`Apple` and `apple` sort together; original casing is kept).
   Numbers inside items sort naturally (`item2` before `item10`).
   Items that compare equal keep their original relative order.
3. **Keep the format**: Each item is reproduced exactly as pasted —
   same casing, punctuation, spacing, and line breaks within the item.
   Do not add, remove, reword, or deduplicate items; duplicates stay.
   Blank lines between items are dropped.
4. **Markers**: For bulleted items (`-`, `*`, `•`, etc.), sort by the
   text after the marker and keep the marker as pasted. For numbered
   items (`1.`, `2)`, etc.), sort by the text after the number and
   renumber sequentially in the same style (`1.`, `2.`, `3.` ...).
5. **Sub-items**: Indented lines belong to the item above them and
   move with it, unchanged and in their original order.
6. **Single-line lists**: If the content is one line of
   separator-delimited items (e.g. comma- or semicolon-separated),
   sort the items and rejoin them with the same separator and spacing
   style, on one line.
7. **Output**: Only the sorted result, in a single code block per
   `<alphalist>` block, including the `<alphalist>` and
   `</alphalist>` tags, with a blank line after the last
   `</alphalist>` (inside the code block). No heading, no explanation
   before or after — unless the user asked for something else in the
   same message.

## Example

Input:

```
<alphalist>
banana
Apple
cherry
apple pie
</alphalist>
```

Output:

```
<alphalist>
Apple
apple pie
banana
cherry
</alphalist>

```
