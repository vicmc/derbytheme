# DERBY GAME CENTER — PS4 Theme

Custom PS4 theme project using the user's original wallpaper unchanged.

## Source artwork
- Put the original wallpaper at `assets/wallpaper.png`.
- Prepare a 1920x1080 16:9 image for the PS4 XMB, preserving the original design and avoiding added text or animation.

## Build status
The repository is being prepared for a phone-friendly GitHub Actions build.

A real installable PS4 theme PKG requires a valid PS4 theme project and a compatible PS4 packaging toolchain. This repository does not include proprietary Sony or third-party Fake PKG executables. Do not report a successful package build unless the required toolchain is legitimately available and the resulting PKG has actually been produced.

## Planned structure
- `assets/`: wallpaper and theme artwork.
- `theme/`: theme metadata and assets.
- `.github/workflows/`: build workflow.
- `dist/`: generated package artifact.
