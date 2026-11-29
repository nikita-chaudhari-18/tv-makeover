# Third-party notices

This repository is a set of notes, package lists, theme settings and helper scripts for use with
**CleanYourTV** (https://github.com/Gathin23/cleanyourtv, tested at commit `3de030d`). CleanYourTV itself is **not**
included here: clone it from upstream.

Some files here are derived from CleanYourTV and are therefore also covered by its licence, reproduced below:

| File(s) here | Derived from (upstream) |
|---|---|
| `lists/batch1.txt` ... `batch5.txt`, `all-disabled.txt`, `reapply.txt` | the package list in `examples/xiaomi-mitv-axfr2/debloat.txt` (a subset, plus packages found on this TV) |
| `theme/home-config.json` | the config keys and structure of the theme `themes/midnight-glass/config.json` (by [ruchira-edirisinghe](https://github.com/ruchira-edirisinghe)) and the key reference in `themes/README.md` |
| `rebuild_photos.sh`, `make_screensaver_photos.py` | drive the repo's `tools/theme.sh` and `addons/photo-screensaver/sync.sh` |

The Sleep Timer and Photo screensaver add-ons referenced in the write-up are third-party add-ons that ship inside CleanYourTV
(Sleep Timer by [@luyzfernando08](https://github.com/luyzfernando08)); they are built from the upstream repo and are not copied here.

## CleanYourTV licence (MIT)

MIT License

Copyright (c) 2026 Gathin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
