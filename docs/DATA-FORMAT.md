# Data format

A backup is one JSON file with one or more shelves. The browser keeps the same data under the key `story-and-art`.
The app ignores anything it doesn't recognize.

| Field | Meaning |
|---|---|
| `app`, `version` | Always `"story-and-art"` and `4` |
| `current` | Id of the open shelf |
| `shelves` | List of shelves, below |

Ids start with a letter and use only lowercase letters, digits and hyphens.

## A shelf

| Field | Meaning |
|---|---|
| `id`, `name` | Required |
| `about` | What goes on the shelf. Shared with an AI when you use **Ask an AI** |
| `backedUp` | Date of the last backup, `YYYY-MM-DD` |
| `sample` | `true` for the made-up sample |
| `groups` | List of `{id, name, note}`, in display order |
| `circles` | List of `{id, name}`: the themes you can tick |
| `diagrams` | List of `{title, circles}` with exactly three circle ids. `heavy` is built in and means weight 3 |
| `titles` | List of titles, below |

## A title

| Field | Values |
|---|---|
| `id`, `title` | Required. A title can appear once for each type |
| `short` | Optional shorter name for the Venn diagrams |
| `type` | `film` (film or show), `written` or `game` |
| `format` | Free text, such as `Novel`, `Manga` or `Role-playing game` |
| `world` | The story world or series. Titles with the same one are linked |
| `versions` | Other types the story or its world exists in |
| `alone` | `true` when it's confirmed there are none |
| `first` | The type it started as, or empty |
| `status` | `next` (to try), `now` (in progress), `done` |
| `group` | A group id, or empty |
| `weight` | `1` light, `2` medium, `3` heavy, `0` not set |
| `ratingStory`, `ratingArt`, `ratingSound` | `1` to `5`, `0` for not rated. Sound is for anything you can hear, so not for books |
| `traits` | List of circle ids |
| `about`, `review`, `service` | Text |
| `finished` | `YYYY-MM-DD` or empty |
| `place` | The bookmark: last chapter or episode finished, or the minute, page, hour or level reached. `0` for none |
| `unit` | `chapter`, `episode`, `minute`, `page`, `hour` or `level`. Empty means the usual one for the type and format |
| `part` | Season or volume the bookmark is in, `0` for none |

## Shared files

**Share** writes the same format plus `"shared": true`. Bookmarks are always left out. Reviews and finish dates are empty unless the owner included
them. A fresh list also has no stars, and every status is `next`.

## Version 3

The same as version 4, without `ratingSound`.

## Version 2

The same as version 3, without `place`, `unit` and `part`.

## Version 1

Version 1 held a single shelf of anime and manga at the top level of the file. It is converted when opened or
restored. When the browser's own data is converted, the original is kept under `story-and-art-v1`.

## AI answers

An AI replies with `{"changes": [...]}` using plain names instead of ids. The message the app writes explains the
shape. Only these fields are read: `title`, `type`, `format`, `storyWorld`, `status` (new entries only), `alsoAs`,
`cameFirst`, `group`, `weight`, `circles`, `summary`, `where`, `reason`. Stars and reviews are never read from an answer.
