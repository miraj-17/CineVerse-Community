# CineVerse Community UI Packs

A public, community-maintained gallery of custom CineVerse interfaces.

- **Submit:** Anyone can contribute a UI Pack through a Pull Request.
- **Review:** Packs are checked before they are merged into the public catalog.
- **Discover:** CineVerse reads `ui-packs.json`; merged entries appear in Community Gallery after Refresh.
- **Safe by design:** UI Packs use CineVerse's declarative native layout format. They cannot replace the player, streaming providers, accounts, APIs, integrations, or Watch Party services, and arbitrary JavaScript/APKs are not executed.

## Submit a UI Pack

1. Fork this repository.
2. Create a folder such as `packs/my-cinematic-theme/`.
3. Add a compatible `ui.json` file in that folder. The file must be a complete CineVerse UI layout (schemaVersion 1 or 2) and include a unique `id`, `name`, `version`, `author`, and `home` layout.
4. Add an entry to `ui-packs.json`:
   ```json
   {
     "manifestUrl": "https://raw.githubusercontent.com/miraj-17/CineVerse-Community/main/packs/my-cinematic-theme/ui.json"
   }
   ```
5. Open a Pull Request. Include screenshots, a short description, and confirmation that you own or may redistribute all included assets. The automatic **Validate Community UI Packs** check must pass before review.

GitHub Actions automatically checks catalog JSON, canonical manifest paths, required metadata, duplicate IDs/URLs, native component and route allowlists, layout depth/count/text limits, and safe local image/font asset paths. It does not execute submitted code or automatically publish submissions. Maintainers still review the layout, links, attribution, licensing, and rendering before merging. **Only merged entries are published in the in-app Community Gallery.** Do not add private links, personal data, executable code, APKs, or copyrighted assets without permission.

## UI Pack format

The app accepts a single JSON layout URL or a ZIP package. For this repository, the easiest contribution is a single `ui.json` file. Example:

```json
{
  "schemaVersion": 2,
  "id": "creator-night-cinema",
  "name": "Night Cinema",
  "version": "1.0.0",
  "versionCode": 1,
  "author": "Your name",
  "description": "A dark cinematic CineVerse layout",
  "theme": {
    "background": "#08090D",
    "surface": "#171A24",
    "text": "#FFFFFF",
    "accent": "#9B6DFF",
    "navigationBackground": "#101116"
  },
  "navigation": [
    {"route": "Home", "label": "Home", "icon": "home"},
    {"route": "Library", "label": "Library", "icon": "library"},
    {"route": "Settings", "label": "Settings", "icon": "settings"}
  ],
  "home": [
    {"type": "heading", "text": "Your cinema", "size": 28, "weight": "bold"},
    {"type": "slot", "name": "continueWatching"},
    {"type": "slot", "name": "discovery"}
  ]
}
```

Supported native components include `column`, `stack`, `row`, `carousel`, `grid`, `card`, `banner`, `text`, `heading`, `label`, `image`, `poster`, `button`, `chip`, `badge`, `icon`, `progress`, `box`, `overlay`, `section`, `spacer`, `divider`, and `slot`. Use app-owned slots to retain real CineVerse features.

## Gallery catalog

The app's public catalog URL is:

`https://raw.githubusercontent.com/miraj-17/CineVerse-Community/main/ui-packs.json`

Add one `manifestUrl` entry per approved pack. For community submissions, use `https://raw.githubusercontent.com/miraj-17/CineVerse-Community/main/packs/<pack-name>/ui.json`. The validator checks that each referenced file exists in the repository. The catalog is limited to 100 entries by the app.

## Licensing and moderation

Contributors are responsible for rights to their designs, fonts, images, and other assets. Include attribution and license details where applicable. Maintainers may reject unsafe, broken, misleading, infringing, or incompatible submissions.
