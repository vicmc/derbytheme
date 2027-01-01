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

if old_category not in text:
    raise SystemExit("Expected category code not found; refusing to patch unknown source version.")
if old_fields not in text:
    raise SystemExit("Expected SFO field code not found; refusing to patch unknown source version.")

text = text.replace(old_category, new_category, 1)
text = text.replace(old_fields, new_fields, 1)
source.write_text(text, encoding="utf-8")
print("Patched OrbisPkgTool for PS4 system-theme SFO metadata.")
