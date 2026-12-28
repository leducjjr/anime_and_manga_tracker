# Data format

A backup is one JSON file, the same data the app keeps in the browser under the key `story-and-art`.
The app ignores anything it doesn't recognize.

| Field | Meaning |
|---|---|
| `app`, `version` | Always `"story-and-art"` and `1` |
| `name` | The shelf's name |
| `backedUp` | Date of the last backup, `YYYY-MM-DD` |
| `sample` | `true` while showing the made-up sample |
| `groups` | List of `{id, name, note}`, in display order |
| `circles` | List of `{id, name}`: the themes you can tick |
| `diagrams` | List of `{title, circles}` with exactly three circle ids. `heavy` is built in and means weight 3 |
| `titles` | List of titles, below |

Ids start with a letter and use only lowercase letters, digits and hyphens.

## A title

| Field | Values |
|---|---|
| `id`, `title` | Required |
| `short` | Optional shorter name for the Venn diagrams |
| `status` | `next` (to try), `now` (in progress), `done` |
| `group` | A group id, or empty |
| `kind` | Empty for a series, `film`, or `manga` when the entry is the manga itself |
| `manga` | `source` (based on a manga), `also` (a manga came later), `only` (no anime), `none`, or empty for not confirmed |
| `weight` | `1` light, `2` medium, `3` heavy, `0` not set |
| `ratingStory`, `ratingArt` | `1` to `5`, `0` for not rated |
| `traits` | List of circle ids |
| `about`, `review`, `service` | Text |
| `finished` | `YYYY-MM-DD` or empty |

## AI answers

An AI replies with `{"changes": [...]}` using plain names instead of ids. The message the app writes explains the
shape. Only these fields are read: `title`, `status` (new titles only), `format`, `mangaLink`, `group`, `weight`,
`circles`, `summary`, `where`, `reason`. Stars and reviews are never read from an answer.
