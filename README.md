# DERBY GAME CENTER PS4 Theme

A static PS4 theme workspace built around the wallpaper uploaded to `assets/`.

## Visual direction

- Original wallpaper used as the home and function-screen background, with no animation or text edits.
- Gold system theme color and gold focus highlight.
- White interface text with a dark shadow for contrast.
- Custom gold-neon content icons for Browser, Disc, Folder, Gallery, Library, Live from PlayStation, Share Play, TV & Video, USB Music and Discover.
- Matching gold-neon function icons for Community, Events, Friends, Messages, Notifications, Party, Power, Settings and Trophies.
- Blue and violet accent glints complement the artwork.

## Build from a phone

1. Open the **Actions** tab in this repository.
2. Select **Build DERBY GAME CENTER PS4 theme workspace**.
3. Tap **Run workflow**.
4. Open the completed run and download the artifact named `DERBY-GAME-CENTER-PS4-THEME-WORKSPACE`.

The workflow creates:
- `Image0/` with PS4-sized background and icon PNG files.
- `theme.xml` with Gold theme color and gold focus styling.
- `sce_sys/param.sfo`.
- `DERBY_GAME_CENTER.gp4`.
- A ZIP containing the complete theme workspace.

## Important packaging note

The artifact is a **theme workspace and GP4 project, not an installable PKG**. A final PKG requires a compatible, authorized PS4 Publishing Tools installation. Proprietary Sony packaging binaries are not included or redistributed by this repository. A successful GitHub Actions run does not mean a PKG has been created or tested on a console.
