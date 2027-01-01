from pathlib import Path

source = Path("tools/OrbisPkgTool/OrbisPkgTool/Pkg/PkgBuilder.cs")
text = source.read_text(encoding="utf-8-sig")

old_category = """        string category = project.VolumeType == VolumeType.PkgPs4Patch
            ? (string.Equals(patchBase?.Sfo?.GetString("CATEGORY")?.Trim(), "gde", StringComparison.OrdinalIgnoreCase)
                ? "gpe" : "gp")
            : "gd";"""
new_category = """        bool isSystemTheme = project.VolumeType == VolumeType.PkgPs4Theme;
        string category = isSystemTheme ? "ac" :
            project.VolumeType == VolumeType.PkgPs4Patch
                ? (string.Equals(patchBase?.Sfo?.GetString("CATEGORY")?.Trim(), "gde", StringComparison.OrdinalIgnoreCase)
                    ? "gpe" : "gp")
                : "gd";"""

old_template = """        if (template != null)
        {
            sfo = CloneSfo(template);
            sfo.SetString("APP_VER", project.AppVersion, 0x8);
            sfo.SetString("CATEGORY", category, 0x4);"""
new_template = """        if (template != null)
        {
            sfo = CloneSfo(template);
            if (isSystemTheme)
            {
                // A system theme is AC content, not an application. Do not
                // inject application-only identity fields into its outer SFO.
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
            sfo.SetString("CATEGORY", category, 0x4);"""

old_fields = """            sfo = new ParamSfo();
            sfo.SetInt("APP_TYPE", 1);
            sfo.SetString("APP_VER", project.AppVersion, 0x8);
            sfo.SetInt("ATTRIBUTE", 0x00800002);
            sfo.SetInt("ATTRIBUTE2", 0);"""
new_fields = """            sfo = new ParamSfo();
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
            sfo.SetInt("ATTRIBUTE2", 0);"""

for label, old in (("category", old_category), ("template SFO", old_template), ("new SFO fields", old_fields)):
    if old not in text:
        raise SystemExit(f"Expected {label} code not found; refusing to patch unknown source version.")

text = text.replace(old_category, new_category, 1)
text = text.replace(old_template, new_template, 1)
text = text.replace(old_fields, new_fields, 1)
source.write_text(text, encoding="utf-8")
print("Patched both generated and template-based PARAM.SFO paths for PS4 system themes.")
