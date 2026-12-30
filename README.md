# Story & Art

**A private shelf for the stories you love, whether you watch, read or play them.** Rate the story, the
artwork and the sound separately, compare versions of the same story, and find what to try next, with help from any AI if you want it.

**[Open the app](https://leducjjr.github.io/anime_and_manga_tracker/app.html)** ·
[Website](https://leducjjr.github.io/anime_and_manga_tracker/)

![The chart view, with made-up titles](docs/images/chart.png)

- **A shelf for each kind of story.** Fantasy, medical dramas, superhero adventures, space operas, or anime and
  manga. Each has its own name, groups and themes.
- **Films and shows, written works, and games.** Compare versions of a story side by side, link titles set in the same
  story world, and note where it started.
- **Bookmarks.** Keep your place by chapter, episode, page, minute, hour or level, and move on with one tap.
- **Chart, List and Venn views.** Groups you name yourself, a list that sorts by any column, and Venn diagrams
  that show, for example, what's funny *and* moving but has no big fights.
- **Separate stars for story, artwork, and music and sound**, plus reviews, weight (light to heavy), and where to find it.
- **Your own groups, circles and diagrams.** Press **Customize**.
- **Share with friends.** Pack the shelves you choose into a file they can open beside their own.
- **Any AI, or none.** The app writes a message for you to paste into any AI chat, and you approve each change it
  suggests. It can't change your stars or reviews.
- **Private.** Everything is saved in your browser. The app makes no connections and has no tracking.
- One HTML file. No account, nothing to install, no build step. MIT license.

## Get started

**Online:** open the [app](https://leducjjr.github.io/anime_and_manga_tracker/app.html).

**On your own computer:** download [`docs/app.html`](docs/app.html) (use the *Download raw file* button), put it
somewhere it can stay, and open it in your browser. Some browsers tie saved data to a file's location, so save a
backup before you move it.

Not sure yet? Choose **Look at a sample** on the welcome screen.

## How the Venn diagrams match titles

Each diagram compares three circles. A title is in a circle when you tick that circle in its details, and in **Heavy
themes** when its weight is Heavy. Stars, reviews and groups make no difference.

To add your own, open **Customize**, press **Add a circle**, then **Add a diagram** and choose three circles. Then tick
the new circle on each title that fits. **How matching works** on the Venn tab has the details, including how an AI can
help.

## Use it with an AI

1. Press **Ask an AI** and choose what you'd like: suggestions, sorting, filling in details, or something else.
2. Press **Copy the message** and paste it into your AI chat. **See exactly what gets copied** shows all of it.
3. Paste the answer back, press **Check the answer**, and untick anything you don't want.

You can undo it afterward. Your reviews are left out unless you tick **Include my reviews**. Whatever you paste into
an AI service is handled under that service's own terms. AI answers can be wrong, especially about where something
streams.

## Back up your shelf

Your shelves are saved only in your browser, not in the page or on a server. Clearing the browser's cookies and site
data erases them.

**Back up** saves one shelf, or all of them, as a file that you can restore here or on another device. Restoring adds
shelves; it never replaces the ones you have. The online and downloaded versions keep separate shelves; a backup moves
between them.

The file is plain JSON, described in [docs/DATA-FORMAT.md](docs/DATA-FORMAT.md).

## Share your bookcase with friends

1. Press **Share** and tick the shelves to send.
2. Choose **My shelves, with my stars** or **A fresh list to try**, which sets every title to *Try next* with no stars or
   reviews. Your reviews and finish dates are left out unless you tick the box for them.
3. Press **Save the file to share**, then email or message it. **Copy the note** gives you instructions to send with it.

Your friend opens the app and chooses **Open a backup or shared file**. If they already have shelves, they press
**Share**, then **Open a shared file**. They get their own copy beside their shelves, and nothing syncs between you.

Don't send a backup file instead: it always includes your reviews.

## Help and contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please don't post your own backup file or reviews in a public issue.
