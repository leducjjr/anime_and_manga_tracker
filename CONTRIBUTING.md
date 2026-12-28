# Getting help and contributing

- **Something broken, or an idea:** open an [issue](https://github.com/leducjjr/anime_and_manga_tracker/issues).
- **Security problems:** see [SECURITY.md](SECURITY.md).

## Keep private data out

Issues are public. Don't post your own backup file, reviews or screenshots of your real shelf. Use the sample
shelf or made-up titles.

## Changing the code

Code changes come as pull requests and are merged after review. Please:

- Keep the app one HTML file (`docs/app.html`) with no build step and no libraries.
- Keep it free of outside requests (no CDNs, fonts or analytics). The page's Content-Security-Policy blocks them.
- Don't add cover art, logos or character images; those belong to their owners.
- Run `python tests/ui_test.py` and add a check for anything you fix or add.
- Add user-visible changes to `CHANGELOG.md` under **Unreleased**.

By contributing you agree that your contribution is licensed under the MIT License.
