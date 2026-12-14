import json
import re
import unittest
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIR = ROOT / "plugins" / "handrail"
SKILLS_DIR = PLUGIN_DIR / "skills"
EXPECTED_SKILLS = {
    "schema-change-safety",
    "dependency-intake",
    "access-control-design",
    "llm-feature-security",
    "change-risk-review",
    "evidence-for-done",
}
ALLOWED_FRONTMATTER = {"name", "description", "license", "metadata"}

# Names that would collide with built-in commands or with plugins already listed in the directory.
FORBIDDEN_SKILL_NAMES = {
    # built-in commands and bundled skills
    "code-review", "review", "simplify", "verify", "run", "batch", "debug", "loop", "doctor", "ship",
    "ship-local", "steward", "security-review", "init", "plan", "goal",
    # obra/superpowers
    "brainstorming", "writing-plans", "executing-plans", "subagent-driven-development",
    "dispatching-parallel-agents", "using-git-worktrees", "finishing-a-development-branch",
    "requesting-code-review", "receiving-code-review", "test-driven-development", "systematic-debugging",
    "verification-before-completion", "writing-skills", "using-superpowers", "condition-based-waiting",
    # mattpocock/skills
    "grill-me", "write-a-prd", "prd-to-plan", "prd-to-issues", "tdd", "improve-codebase-architecture",
    "triage-issue", "request-refactor-plan",
}
INSTALL_TEXT = re.compile(
    r"git\s+clone|\bcurl\s|\bwget\s|pip3?\s+install|\bnpm\s+(i|install|ci)\b|\bnpx\s|\bpnpm\s+(add|install)\b|"
    r"\byarn\s+(add|install)\b|brew\s+install|apt(-get)?\s+install|cargo\s+install|go\s+install",
    re.IGNORECASE,
)
# The directory's automated policy check matches words anywhere in the plugin folder (README and plugin.json
# included): install steps, download and shell commands, package manager names, $VARIABLES and names of config or
# secret files. Web addresses are stripped before matching.
FLAGGED_TERMS = re.compile(
    r"\b(npm|npx|pnpm|yarn|pip3?|pipx|poetry|uv|conda|cargo|gem|bundler?|composer|nuget|brew|apt(-get)?|yum|dnf|"
    r"choco|winget|scoop|maven|mvn|gradle|deno|bun)\b"
    r"|\b(curl|wget|bash|zsh|powershell|chmod|sudo|eval|exec)\b|git\s+clone|go\s+(get|install|mod)"
    r"|\$\{?[A-Za-z_][\w.]*\}?"
    r"|\.mcp\.json|\.env\b|\.npmrc|\.pypirc|\.netrc|\bcredentials?\b|id_rsa|settings(\.local)?\.json|plugin\.json"
    r"|package(-lock)?\.json|requirements\.txt|\.git-credentials|kubeconfig|go\.(mod|sum)|Dockerfile"
    r"|\b(install|installs|installed|installing|download|downloads)\b"
    # agent files and config paths, hook names, CLI options and slash commands
    r"|\b(CLAUDE|AGENTS|GEMINI|REVIEW|SKILL)(\.local)?\.md\b|~/|\.cursorrules"
    r"|\b(SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit|SubagentStop|PreCompact)\b|\bhooks?\b"
    r"|(?<![\w-])--[a-z][\w-]+|(?<![\w/.:#])/[a-z][a-z-]{2,}\b"
    # addresses, character codes, code-like names, links that are not plain [text](target)
    r"|\b\d{1,3}(\.\d{1,3}){3}\b|\blocalhost\b|::1\b|\bfd00::"
    r"|&#?\w+;|\\u[0-9a-fA-F]{4}"
    r"|\b(window|document|location|process|crypto|hmac|os|subprocess)\.\w+|\w+\(\)"
    r"|\[[^\]]*\]\([^)]*\s[^)]*\)|<https?://",
    re.IGNORECASE,
)
# A code span may hold SQL or a plain word, not a key, header, function, path, flag or identifier.
RISKY_CODE_SPAN = re.compile(r"`([^`]*([=/$~]|--|\.\w|\(\)|[a-z][A-Z]|^[A-Z][a-z]+-[A-Z])[^`]*)`")
URL = re.compile(r"https?://[^\s)>\]]+")


def frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert m, "SKILL.md must start with YAML frontmatter on line 1"
    fields: dict[str, str] = {}
    top_keys: list[str] = []
    key = None
    for line in m.group(1).splitlines():
        top = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if top and not line.startswith(" "):
            key = top.group(1)
            top_keys.append(key)
            fields[key] = top.group(2).strip().strip('"').strip()
        elif key and line.startswith(" "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, top_keys


def plugin_files():
    return [p for p in PLUGIN_DIR.rglob("*") if p.is_file()]


def without_code_blocks(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


class ManifestTests(unittest.TestCase):
    def test_versions_agree(self):
        plugin = json.loads((PLUGIN_DIR / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entry = next(p for p in market["plugins"] if p["name"] == plugin["name"])
        self.assertEqual(plugin["name"], "handrail")
        self.assertEqual(entry["source"], "./plugins/handrail")
        self.assertEqual(entry["version"], plugin["version"])
        for skill in SKILLS_DIR.glob("*/SKILL.md"):
            version = re.search(r"^\s+version:\s*\"?([^\"\s]+)\"?", skill.read_text(encoding="utf-8"), re.M)
            self.assertIsNotNone(version, f"metadata.version missing in {skill.parent.name}")
            self.assertEqual(version.group(1), plugin["version"], skill.parent.name)

    def test_listing_fields_present(self):
        plugin = json.loads((PLUGIN_DIR / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        for field in ("description", "author", "version", "license", "supportUrl", "privacyPolicyUrl", "icon"):
            self.assertIn(field, plugin)
        icon = (PLUGIN_DIR / plugin["icon"]).resolve()
        self.assertTrue(icon.is_file() and icon.suffix == ".png", f"icon not found: {plugin['icon']}")
        self.assertEqual(icon, (PLUGIN_DIR / ".claude-plugin" / "icon.png").resolve(), "the directory expects .claude-plugin/icon.png")

    def test_no_root_plugin_manifest(self):
        for path in (ROOT / "plugin.json", ROOT / ".claude-plugin" / "plugin.json"):
            self.assertFalse(path.exists(), f"plugin manifest at repository root: {path.relative_to(ROOT)}")


class PluginFolderTests(unittest.TestCase):
    def test_only_directory_safe_files(self):
        reserved = {"claude.md", "claude.local.md", "agents.md"}
        files = plugin_files()
        self.assertLess(len(files), 512)
        for path in files:
            rel = path.relative_to(PLUGIN_DIR)
            self.assertTrue(path.suffix in {".md", ".json", ".png"} or path.name == "LICENSE", f"not allowed: {rel}")
            self.assertNotIn(path.name.lower(), reserved, f"reserved name: {rel}")
            self.assertNotIn(path.name, {".DS_Store", "Thumbs.db"})
            self.assertLess(path.stat().st_size, 256 * 1024, f"too large: {rel}")
            if path.suffix != ".png":
                self.assertFalse(path.read_text(encoding="utf-8").startswith("#!"), f"shebang: {rel}")

    def test_no_install_instructions(self):
        for path in plugin_files():
            if path.suffix != ".md":
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                self.assertIsNone(INSTALL_TEXT.search(line), f"install text in {path.relative_to(PLUGIN_DIR)}: {line.strip()}")

    def test_no_terms_the_directory_check_flags(self):
        hits = []
        for path in plugin_files():
            if path.suffix not in (".md", ".json"):
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if path.name == "plugin.json" and '"icon"' in line:
                    continue  # the portal requires .claude-plugin/icon.png
                text = URL.sub("", line)
                for m in (FLAGGED_TERMS.search(text), RISKY_CODE_SPAN.search(text)):
                    if m:
                        hits.append(f"{path.relative_to(PLUGIN_DIR)}:{n}: {m.group(0)}")
        self.assertEqual(hits, [], "terms the directory check flags; the setup line belongs in the root README only")

    def test_no_hidden_or_bidi_characters(self):
        hidden = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
        for path in plugin_files():
            if path.suffix == ".png":
                continue
            self.assertIsNone(hidden.search(path.read_text(encoding="utf-8")), f"hidden character in {path.name}")

    def test_no_attribution_to_claude_or_anthropic(self):
        pattern = re.compile(r"co-authored-by|generated with|noreply@anthropic", re.IGNORECASE)
        for path in plugin_files():
            if path.suffix == ".png":
                continue
            self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), path.name)

    def test_readme_has_examples_and_setup_line_only_at_root(self):
        readme = (PLUGIN_DIR / "README.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(len(without_code_blocks(readme).split()), 40)
        self.assertNotIn("/plugin install", readme)
        self.assertIn("/plugin install handrail", (ROOT / "README.md").read_text(encoding="utf-8"))
        examples = re.findall(r"^\s*[-*]\s+\*\*Example", readme, re.M) + re.findall(r"^#{2,4}\s+Example", readme, re.M)
        self.assertGreaterEqual(len(examples), 3, "README needs at least three examples")


class SkillTests(unittest.TestCase):
    def skills(self):
        return sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())

    def test_expected_skill_set(self):
        self.assertEqual({p.name for p in self.skills()}, EXPECTED_SKILLS)

    def test_frontmatter(self):
        for skill in self.skills():
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            fm, keys = frontmatter(text)
            self.assertLessEqual(set(keys), ALLOWED_FRONTMATTER, f"{skill.name}: extra keys {set(keys) - ALLOWED_FRONTMATTER}")
            name = fm["name"]
            self.assertEqual(name, skill.name)
            self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(name), 64)
            self.assertNotRegex(name, r"claude|anthropic")
            self.assertNotIn(name, FORBIDDEN_SKILL_NAMES)
            desc = fm["description"]
            self.assertTrue(desc)
            self.assertLessEqual(len(desc), 400, f"{skill.name}: description has {len(desc)} chars")
            self.assertIn("Not for", desc, skill.name)
            self.assertNotRegex(desc + name, r"[<>]")

    def test_skill_size(self):
        for skill in self.skills():
            lines = len((skill / "SKILL.md").read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(lines, 500, skill.name)
            if lines > 150:
                warnings.warn(f"{skill.name}: SKILL.md has {lines} lines (target 150)")

    def test_references_linked_dated_and_local(self):
        for skill in self.skills():
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            linked = set(re.findall(r"references/([A-Za-z0-9_.-]+\.md)", text))
            on_disk = {p.name for p in (skill / "references").glob("*.md")} if (skill / "references").exists() else set()
            self.assertEqual(linked, on_disk, skill.name)
            for ref in (skill / "references").glob("*.md") if on_disk else []:
                body = ref.read_text(encoding="utf-8")
                self.assertRegex(body, r"Last verified: \d{4}-\d{2}-\d{2}", ref.name)
                self.assertIn("https://", body, ref.name)
                self.assertRegex(body, r"(?im)^#+\s*Not verified", ref.name)
            for target in re.findall(r"\]\(([^)#]+)\)", text):
                if target.startswith("http"):
                    continue
                self.assertNotIn("..", target, f"{skill.name}: link leaves the skill folder: {target}")
                self.assertTrue((skill / target).exists(), f"{skill.name}: broken link {target}")

    def test_no_pseudo_commands_or_old_namespace(self):
        pattern = re.compile(r"engineering-playbook:|REQUIRED SUB-SKILL|(?<![\w/])/(spec|build|test|ideate)\b")
        for path in SKILLS_DIR.rglob("*.md"):
            self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), path.relative_to(SKILLS_DIR))

    def test_no_shouting_or_emoji(self):
        emoji = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
        for path in SKILLS_DIR.rglob("*.md"):
            body = without_code_blocks(path.read_text(encoding="utf-8"))
            self.assertIsNone(emoji.search(body), f"emoji in {path.relative_to(SKILLS_DIR)}")
            shouts = re.findall(r"\b(MUST|NEVER|ALWAYS)\b", body)
            if shouts:
                warnings.warn(f"{path.relative_to(SKILLS_DIR)}: {len(shouts)} uppercase MUST/NEVER/ALWAYS")


class RepositoryTests(unittest.TestCase):
    def test_no_secrets_or_private_paths(self):
        patterns = [r"sk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{20,}", r"C:\\Users\\", r"/home/[a-z]+/",
                    r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com)[A-Za-z0-9.-]+\.[a-z]{2,}"]
        skip_dirs = {".git", "__pycache__", "reference", ".claude", "graphify-out"}
        for path in ROOT.rglob("*"):
            if not path.is_file() or skip_dirs & set(path.relative_to(ROOT).parts):
                continue
            if path.suffix in {".png", ".pyc"} or path.name in {"test_plugin_structure.py", "CLAUDE.local.md"}:
                continue
            body = path.read_text(encoding="utf-8", errors="ignore")
            for pat in patterns:
                self.assertIsNone(re.search(pat, body), f"{pat} matched in {path.relative_to(ROOT)}")

    def test_gitattributes_has_no_export_rules(self):
        attrs = ROOT / ".gitattributes"
        if attrs.exists():
            self.assertNotRegex(attrs.read_text(encoding="utf-8"), r"export-ignore|export-subst|filter=")


if __name__ == "__main__":
    unittest.main()
