from pathlib import Path

source = Path("tools/OrbisPkgTool/OrbisPkgTool/Pkg/PkgBuilder.cs")
text = source.read_text(encoding="utf-8-sig")

replacements = [
("""        string category = project.VolumeType == VolumeType.PkgPs4Patch
            ? (string.Equals(patchBase?.Sfo?.GetString("CATEGORY")?.Trim(), "gde", StringComparison.OrdinalIgnoreCase)
                ? "gpe" : "gp")
            : "gd";""",
"""        bool isSystemTheme = project.VolumeType == VolumeType.PkgPs4Theme;
        string category = isSystemTheme ? "ac" :
            project.VolumeType == VolumeType.PkgPs4Patch
                ? (string.Equals(patchBase?.Sfo?.GetString("CATEGORY")?.Trim(), "gde", StringComparison.OrdinalIgnoreCase)
                    ? "gpe" : "gp")
                : "gd";"""),
("""        if (template != null)
        {
            sfo = CloneSfo(template);
            sfo.SetString("APP_VER", project.AppVersion, 0x8);
            sfo.SetString("CATEGORY", category, 0x4);""",
"""        if (template != null)
        {
            sfo = CloneSfo(template);
            if (isSystemTheme)
            {
                // A system theme is AC content, not an application.
                sfo.Values.RemoveAll(v =>
                    string.Equals(v.Key, "APP_TYPE", StringComparison.OrdinalIgnoreCase) ||
                    string.Equals(v.Key, "APP_VER", StringComparison.OrdinalIgnoreCase));
                sfo.SetInt("ATTRIBUTE", 0);
                sfo.SetInt("IRO_TAG", 2);
                sfo.SetString("CONTENT_VER", project.Version, 0x8);
            }
            else
            {
                sfo.SetString("APP_VER", project.AppVersion, 0x8);
            }
            sfo.SetString("CATEGORY", category, 0x4);"""),
("""        else
        {
            sfo = new ParamSfo();
            if (isSystemTheme)
            {
                // PS4 system software themes require ATTRIBUTE=0, CATEGORY=ac and IRO_TAG=2.
                sfo.SetInt("ATTRIBUTE", 0);
                sfo.SetInt("IRO_TAG", 2);
                sfo.SetString("CONTENT_VER", project.Version, 0x8);
            }
            else
            {
                sfo.SetInt("APP_TYPE", 1);
                sfo.SetString("APP_VER", project.AppVersion, 0x8);
                sfo.SetInt("ATTRIBUTE", 0x00800002);
            }
            sfo.SetInt("ATTRIBUTE2", 0);
            sfo.SetString("CATEGORY", category, 0x4);
            sfo.SetString("CONTENT_ID", project.ContentId, 0x30);
            sfo.SetInt("DEV_FLAG", 0);
            sfo.SetInt("DOWNLOAD_DATA_SIZE", 0);
            sfo.SetString("FORMAT", "obs", 0x4);
            sfo.SetInt("PARENTAL_LEVEL", 5);
            sfo.SetInt("REMOTE_PLAY_KEY_ASSIGN", 0);
            for (int i = 1; i <= 7; i++) sfo.SetString($"SERVICE_ID_ADDCONT_ADD_{i}", "", 0x14);
            sfo.SetInt("SYSTEM_VER", 0x02700000);
            sfo.SetString("TITLE", project.Title, 0x80);
            sfo.SetString("TITLE_ID", project.TitleId, 0xC);
            for (int i = 1; i <= 4; i++) sfo.SetInt($"USER_DEFINED_PARAM_{i}", 0);
            sfo.SetString("VERSION", project.Version, 0x8);
        }""",
"""        else
        {
            sfo = new ParamSfo();
            if (isSystemTheme)
            {
                // Match the retail system-theme PARAM.SFO profile.
                sfo.SetInt("ATTRIBUTE", 0);
                sfo.SetString("CATEGORY", "ac", 0x4);
                sfo.SetString("CONTENT_ID", project.ContentId, 0x30);
                sfo.SetString("FORMAT", "obs", 0x4);
                sfo.SetString("TITLE", project.Title, 0x80);
                sfo.SetString("TITLE_ID", project.TitleId, 0xC);
                sfo.SetString("VERSION", project.Version, 0x8);
                sfo.SetInt("IRO_TAG", 2);
                sfo.SetString("CONTENT_VER", project.Version, 0x8);
            }
            else
            {
                sfo.SetInt("APP_TYPE", 1);
                sfo.SetString("APP_VER", project.AppVersion, 0x8);
                sfo.SetInt("ATTRIBUTE", 0x00800002);
                sfo.SetInt("ATTRIBUTE2", 0);
                sfo.SetString("CATEGORY", category, 0x4);
                sfo.SetString("CONTENT_ID", project.ContentId, 0x30);
                sfo.SetInt("DEV_FLAG", 0);
                sfo.SetInt("DOWNLOAD_DATA_SIZE", 0);
                sfo.SetString("FORMAT", "obs", 0x4);
                sfo.SetInt("PARENTAL_LEVEL", 5);
                sfo.SetInt("REMOTE_PLAY_KEY_ASSIGN", 0);
                for (int i = 1; i <= 7; i++) sfo.SetString($"SERVICE_ID_ADDCONT_ADD_{i}", "", 0x14);
                sfo.SetInt("SYSTEM_VER", 0x02700000);
                sfo.SetString("TITLE", project.Title, 0x80);
                sfo.SetString("TITLE_ID", project.TitleId, 0xC);
                for (int i = 1; i <= 4; i++) sfo.SetInt($"USER_DEFINED_PARAM_{i}", 0);
                sfo.SetString("VERSION", project.Version, 0x8);
            }
        }"""),
("""        entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoChunkDat, Name = "playgo-chunk.dat", Data = MakePlayGoChunkDat(1) });
        entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoChunkSha, Name = "playgo-chunk.sha", Data = new byte[4] });
        entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoManifestXml, Name = "playgo-manifest.xml", Data = MakePlayGoManifest() });""",
"""        // System themes have no PlayGo chunk metadata or chunk payloads.
        if (project.VolumeType != VolumeType.PkgPs4Theme)
        {
            entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoChunkDat, Name = "playgo-chunk.dat", Data = MakePlayGoChunkDat(1) });
            entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoChunkSha, Name = "playgo-chunk.sha", Data = new byte[4] });
            entries.Add(new BuildEntry { Id = PkgEntryIds.PlaygoManifestXml, Name = "playgo-manifest.xml", Data = MakePlayGoManifest() });
        }""")
]

for index, (old, new) in enumerate(replacements, 1):
    if old not in text:
        raise SystemExit(f"Expected OrbisPkgTool code block {index} not found; refusing to patch unknown source version.")
    text = text.replace(old, new, 1)

source.write_text(text, encoding="utf-8")
print("Patched OrbisPkgTool with the retail system-theme SFO profile and no PlayGo payload.")
