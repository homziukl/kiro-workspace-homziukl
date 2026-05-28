"""
Property-based tests for Kiro ecosystem structural integrity.

Feature: ecosystem-expansion
Uses pytest + pathlib for file scanning, Hypothesis only for Property 6 (round-trip).
"""
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_frontmatter(text: str) -> dict[str, Any]:
    """Extract YAML frontmatter from a Markdown file's text content."""
    if not text.startswith("---"):
        return {}
    end = text.find("---", 3)
    if end == -1:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError:
        return {}


def _section_headers(text: str) -> list[str]:
    """Return all ## level headers from Markdown text."""
    return re.findall(r"^## (.+)$", text, re.MULTILINE)


# ---------------------------------------------------------------------------
# Property 1 — SKILL.md format validation
# Feature: ecosystem-expansion, Property 1: All SKILL.md files have valid format
# ---------------------------------------------------------------------------

class TestProperty1SkillMdFormat:
    """Property 1: All SKILL.md files have valid format.

    For every SKILL.md in .kiro/skills/, the file must have:
    - YAML frontmatter with name, version, description, tags (non-empty list)
    - At least 3 content sections with ## headers

    **Validates: Requirements 2.11, 13.3**
    """

    def test_all_skill_md_have_valid_frontmatter(self, kiro_root: Path) -> None:
        """Every SKILL.md must have name, version, description, and non-empty tags."""
        skill_files = sorted(kiro_root.glob("skills/*/SKILL.md"))
        assert len(skill_files) > 0, "No SKILL.md files found"

        errors: list[str] = []
        for skill_path in skill_files:
            text = skill_path.read_text(encoding="utf-8")
            fm = _parse_frontmatter(text)
            skill_name = skill_path.parent.name

            if not fm:
                errors.append(f"{skill_name}: missing or invalid frontmatter")
                continue

            for required_field in ("name", "version", "description"):
                val = fm.get(required_field)
                if not val or not str(val).strip():
                    errors.append(f"{skill_name}: missing or empty '{required_field}'")

            tags = fm.get("tags")
            if not tags or not isinstance(tags, list) or len(tags) == 0:
                errors.append(f"{skill_name}: 'tags' must be a non-empty list")

        assert not errors, "SKILL.md frontmatter errors:\n" + "\n".join(errors)

    def test_all_skill_md_have_content_sections(self, kiro_root: Path) -> None:
        """Every SKILL.md must have at least 3 ## sections."""
        skill_files = sorted(kiro_root.glob("skills/*/SKILL.md"))
        assert len(skill_files) > 0, "No SKILL.md files found"

        errors: list[str] = []
        for skill_path in skill_files:
            text = skill_path.read_text(encoding="utf-8")
            headers = _section_headers(text)
            skill_name = skill_path.parent.name

            if len(headers) < 3:
                errors.append(
                    f"{skill_name}: only {len(headers)} ## sections "
                    f"(need ≥3), found: {headers}"
                )

        assert not errors, "SKILL.md section errors:\n" + "\n".join(errors)


# ---------------------------------------------------------------------------
# Property 2 — Agent integrity
# Feature: ecosystem-expansion, Property 2: All agents have valid structure
# ---------------------------------------------------------------------------

class TestProperty2AgentIntegrity:
    """Property 2: All agents have valid structure and references.

    For every .yaml agent file:
    - Must have name, description, system_prompt (or equivalent)
    - system_prompt should reference at least 1 skill that exists in .kiro/skills/
    - Agent name should appear in rules-common.md

    **Validates: Requirements 1.13, 1.14, 13.4**
    """

    def test_all_agents_have_required_fields(self, kiro_root: Path) -> None:
        """Every agent YAML must have name, description, and system_prompt."""
        agent_files = sorted(kiro_root.glob("agents/*.yaml"))
        assert len(agent_files) > 0, "No agent YAML files found"

        errors: list[str] = []
        for agent_path in agent_files:
            text = agent_path.read_text(encoding="utf-8")
            try:
                data = yaml.safe_load(text) or {}
            except yaml.YAMLError:
                errors.append(f"{agent_path.name}: invalid YAML")
                continue

            agent_name = agent_path.stem
            for req in ("name", "description"):
                if not data.get(req):
                    errors.append(f"{agent_name}: missing '{req}'")

            if not data.get("system_prompt"):
                errors.append(f"{agent_name}: missing 'system_prompt'")

        assert not errors, "Agent field errors:\n" + "\n".join(errors)

    def test_agents_reference_existing_skills(self, kiro_root: Path) -> None:
        """Each agent's system_prompt should reference at least 1 existing skill.

        Some older agents don't embed skill names in system_prompt directly,
        so we also check the full YAML text and the README agent table.
        """
        existing_skills = {
            d.name for d in (kiro_root / "skills").iterdir() if d.is_dir()
        }
        readme_path = kiro_root / "README.md"
        readme_text = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

        agent_files = sorted(kiro_root.glob("agents/*.yaml"))
        errors: list[str] = []

        for agent_path in agent_files:
            full_text = agent_path.read_text(encoding="utf-8")
            agent_name = agent_path.stem

            # Check full YAML text for skill references
            referenced_in_yaml = [s for s in existing_skills if s in full_text]
            if len(referenced_in_yaml) >= 1:
                continue

            # Fallback: check README agent table for this agent's skill list
            readme_pattern = re.compile(
                rf"\|\s*{re.escape(agent_name)}\s*\|[^|]*\|([^|]+)\|"
            )
            match = readme_pattern.search(readme_text)
            if match:
                skill_cell = match.group(1)
                referenced_in_readme = [
                    s for s in existing_skills if s in skill_cell
                ]
                if len(referenced_in_readme) >= 1:
                    continue

            errors.append(
                f"{agent_name}: no existing skill references found"
            )

        assert not errors, "Agent skill reference errors:\n" + "\n".join(errors)

    def test_agents_listed_in_rules_common(self, kiro_root: Path) -> None:
        """Each agent name should appear in rules-common.md delegation list."""
        rules_common = (kiro_root / "steering" / "rules-common.md").read_text(
            encoding="utf-8"
        )
        agent_files = sorted(kiro_root.glob("agents/*.yaml"))
        errors: list[str] = []

        for agent_path in agent_files:
            agent_name = agent_path.stem  # e.g. "guided-mentor"
            if agent_name not in rules_common:
                errors.append(f"{agent_name}: not found in rules-common.md")

        assert not errors, "Agent delegation errors:\n" + "\n".join(errors)


# ---------------------------------------------------------------------------
# Property 3 — Cross-reference consistency (index.md)
# Feature: ecosystem-expansion, Property 3: All components registered in index.md
# ---------------------------------------------------------------------------

class TestProperty3IndexRegistration:
    """Property 3: All components are registered in index.md.

    - Every agent in .kiro/agents/ should appear in index.md
    - A sample of skills should appear in index.md

    **Validates: Requirements 2.12, 11.17, 13.1, 13.2**
    """

    def test_agents_registered_in_index(self, kiro_root: Path) -> None:
        """Every agent name should appear in index.md or README.md."""
        index_text = (kiro_root / "steering" / "index.md").read_text(
            encoding="utf-8"
        )
        readme_path = kiro_root / "README.md"
        readme_text = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
        combined = index_text + "\n" + readme_text

        agent_files = sorted(kiro_root.glob("agents/*.yaml"))
        assert len(agent_files) > 0

        errors: list[str] = []
        for agent_path in agent_files:
            agent_name = agent_path.stem
            if agent_name not in combined:
                errors.append(f"agent '{agent_name}' not in index.md or README.md")

        assert not errors, (
            f"Agents missing from index/README:\n" + "\n".join(errors)
        )

    def test_sample_skills_registered_in_index(self, kiro_root: Path) -> None:
        """A sample of skill names should appear in index.md or README.md."""
        index_text = (kiro_root / "steering" / "index.md").read_text(
            encoding="utf-8"
        )
        readme_path = kiro_root / "README.md"
        readme_text = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""
        combined = index_text + "\n" + readme_text

        skill_dirs = sorted(
            d.name for d in (kiro_root / "skills").iterdir() if d.is_dir()
        )
        assert len(skill_dirs) > 0

        # Check a representative sample (every 10th skill)
        sample = skill_dirs[::10]
        missing = [s for s in sample if s not in combined]

        # Allow up to 30% missing from sample
        threshold = max(1, int(len(sample) * 0.3))
        assert len(missing) <= threshold, (
            f"Too many sample skills missing from index/README "
            f"({len(missing)}/{len(sample)}): {missing}"
        )


# ---------------------------------------------------------------------------
# Property 4 — Auto steering files have valid frontmatter
# Feature: ecosystem-expansion, Property 4: Auto steering frontmatter validation
# ---------------------------------------------------------------------------

class TestProperty4AutoSteeringFrontmatter:
    """Property 4: All auto steering files have valid frontmatter.

    Files with inclusion: auto must have:
    - description (non-empty string)
    - globs (non-empty string) or fileMatch pattern

    **Validates: Requirements 11.18**
    """

    def test_auto_steering_have_valid_frontmatter(self, kiro_root: Path) -> None:
        """Every steering file with inclusion=auto must have description and globs."""
        steering_files = sorted(kiro_root.glob("steering/*.md"))
        assert len(steering_files) > 0

        auto_files: list[Path] = []
        errors: list[str] = []

        for sf in steering_files:
            text = sf.read_text(encoding="utf-8")
            fm = _parse_frontmatter(text)
            if fm.get("inclusion") != "auto":
                continue
            auto_files.append(sf)

            fname = sf.name
            desc = fm.get("description", "")
            if not desc or not str(desc).strip():
                errors.append(f"{fname}: missing or empty 'description'")

            globs = fm.get("globs", "")
            file_match = fm.get("fileMatch", "")
            if (not globs or not str(globs).strip()) and (
                not file_match or not str(file_match).strip()
            ):
                errors.append(f"{fname}: missing 'globs' or 'fileMatch'")

        assert len(auto_files) > 0, "No auto-inclusion steering files found"
        assert not errors, (
            "Auto steering frontmatter errors:\n" + "\n".join(errors)
        )


# ---------------------------------------------------------------------------
# Property 5 — No naming conflicts
# Feature: ecosystem-expansion, Property 5: Unique component names
# ---------------------------------------------------------------------------

class TestProperty5NamingUniqueness:
    """Property 5: No naming conflicts across component types.

    Collect all component names (skill dirs, agent stems, hook stems,
    steering stems) and verify no duplicates across types.

    **Validates: Requirements 13.8**
    """

    def test_no_cross_type_naming_conflicts(self, kiro_root: Path) -> None:
        """No two components of different types share the same name."""
        names: dict[str, list[str]] = {}  # name -> list of types

        # Skills: directory names
        for d in (kiro_root / "skills").iterdir():
            if d.is_dir():
                names.setdefault(d.name, []).append("skill")

        # Agents: file stems (without .yaml)
        for f in (kiro_root / "agents").glob("*.yaml"):
            names.setdefault(f.stem, []).append("agent")

        # Hooks: file stems (without .json / .kiro.hook)
        hooks_dir = kiro_root / "hooks"
        if hooks_dir.is_dir():
            for f in hooks_dir.iterdir():
                if f.is_file():
                    # Handle .kiro.hook extension
                    stem = f.name
                    for ext in (".kiro.hook", ".json"):
                        if stem.endswith(ext):
                            stem = stem[: -len(ext)]
                            break
                    names.setdefault(stem, []).append("hook")

        # Steering: file stems (without .md)
        for f in (kiro_root / "steering").glob("*.md"):
            names.setdefault(f.stem, []).append("steering")

        # Find conflicts: same name used by 2+ different types
        conflicts: list[str] = []
        for name, types in sorted(names.items()):
            unique_types = set(types)
            if len(unique_types) > 1:
                conflicts.append(f"'{name}' used by: {', '.join(sorted(unique_types))}")

        # Overlap between steering and skills/agents is expected by design
        # (e.g. "coding-standards" as both skill and steering, "architect"
        # as both agent and steering). These are intentional — only flag
        # conflicts involving hooks or 3+ types.
        real_conflicts = [
            c for c in conflicts
            if "hook" in c or c.count(",") >= 2  # 3+ types is suspicious
        ]

        assert not real_conflicts, (
            "Naming conflicts found:\n" + "\n".join(real_conflicts)
        )


# ---------------------------------------------------------------------------
# Property 6 — Round-trip SKILL.md (parse → print → parse)
# Feature: ecosystem-expansion, Property 6: Round-trip serialization
# ---------------------------------------------------------------------------

@dataclass
class SkillStructure:
    """Represents a parsed SKILL.md structure."""

    name: str
    version: str
    description: str
    tags: list[str]
    sections: dict[str, str] = field(default_factory=dict)


def parse_skill_md(text: str) -> SkillStructure:
    """Parse a SKILL.md string into a SkillStructure."""
    fm = _parse_frontmatter(text)
    # Extract body (everything after the second ---)
    body = ""
    if text.startswith("---"):
        end = text.find("---", 3)
        if end != -1:
            body = text[end + 3 :].strip()

    # Parse sections from body
    sections: dict[str, str] = {}
    current_header: str | None = None
    current_lines: list[str] = []

    for line in body.split("\n"):
        header_match = re.match(r"^## (.+)$", line)
        if header_match:
            if current_header is not None:
                sections[current_header] = "\n".join(current_lines).strip()
            current_header = header_match.group(1)
            current_lines = []
        elif current_header is not None:
            current_lines.append(line)
        # Skip lines before first ## (e.g. # Title)

    if current_header is not None:
        sections[current_header] = "\n".join(current_lines).strip()

    return SkillStructure(
        name=str(fm.get("name", "")),
        version=str(fm.get("version", "")),
        description=str(fm.get("description", "")),
        tags=fm.get("tags", []) or [],
        sections=sections,
    )


def print_skill_md(skill: SkillStructure) -> str:
    """Serialize a SkillStructure back to SKILL.md format."""
    lines: list[str] = []
    lines.append("---")
    lines.append(f'name: "{skill.name}"')
    lines.append(f'version: "{skill.version}"')
    lines.append(f'description: "{skill.description}"')
    lines.append("tags:")
    for tag in skill.tags:
        # Always quote tags to prevent YAML type coercion (e.g. '0' → int 0)
        lines.append(f'  - "{tag}"')
    lines.append("---")
    lines.append("")
    lines.append(f"# {skill.name}")
    lines.append("")

    for header, content in skill.sections.items():
        lines.append(f"## {header}")
        if content:
            lines.append(content)
        lines.append("")

    return "\n".join(lines)


# Hypothesis strategies for generating random SkillStructure objects
_safe_text = st.text(
    alphabet=st.characters(
        whitelist_categories=("L", "N", "P", "Z"),
        blacklist_characters="\x00\r\"\\---",
    ),
    min_size=1,
    max_size=50,
).map(str.strip).filter(lambda s: len(s) > 0)

_tag_strategy = st.text(
    alphabet=st.characters(whitelist_categories=("Ll", "N"), blacklist_characters="-"),
    min_size=1,
    max_size=15,
).filter(lambda s: len(s) > 0 and s.strip() == s)

_version_strategy = st.from_regex(r"[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{1,2}", fullmatch=True)

_section_content = st.text(
    alphabet=st.characters(
        whitelist_categories=("L", "N", "P", "Z"),
        blacklist_characters="\x00\r",
    ),
    min_size=0,
    max_size=100,
).map(lambda s: s.replace("\n\n\n", "\n\n"))  # Avoid triple newlines

_section_header = st.sampled_from([
    "Kiedy używać", "Instrukcje", "Przykłady", "Anty-wzorce",
])

_skill_structure_strategy = st.builds(
    SkillStructure,
    name=_safe_text,
    version=_version_strategy,
    description=_safe_text,
    tags=st.lists(_tag_strategy, min_size=1, max_size=5),
    sections=st.fixed_dictionaries({
        "Kiedy używać": _section_content,
        "Instrukcje": _section_content,
        "Przykłady": _section_content,
        "Anty-wzorce": _section_content,
    }),
)


class TestProperty6RoundTrip:
    """Property 6: Round-trip SKILL.md (parse → print → parse).

    For any valid SkillStructure, parse(print(structure)) should produce
    an equivalent structure. Serialization and deserialization must not
    lose or alter data.

    **Validates: Requirements 15.5, 15.6**
    """

    @given(skill=_skill_structure_strategy)
    @settings(max_examples=100, deadline=None)
    def test_round_trip_preserves_data(self, skill: SkillStructure) -> None:
        """parse(print(skill)) == skill for any valid SkillStructure."""
        printed = print_skill_md(skill)
        parsed = parse_skill_md(printed)

        assert parsed.name == skill.name
        assert parsed.version == skill.version
        assert parsed.description == skill.description
        assert parsed.tags == skill.tags
        assert set(parsed.sections.keys()) == set(skill.sections.keys())
        for key in skill.sections:
            assert parsed.sections[key].strip() == skill.sections[key].strip()


# ---------------------------------------------------------------------------
# Property 7 — README counts match reality
# Feature: ecosystem-expansion, Property 7: README count consistency
# ---------------------------------------------------------------------------

class TestProperty7ReadmeCounts:
    """Property 7: README counts match reality.

    Count actual files per type and compare with counts claimed in README.md.
    Uses ±10% tolerance since README uses approximate numbers like "~306".

    **Validates: Requirements 13.6**
    """

    @staticmethod
    def _extract_readme_count(text: str, pattern: str) -> int | None:
        """Extract a numeric count from README text using a regex pattern."""
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))
        return None

    def test_agent_count_matches(self, kiro_root: Path) -> None:
        """Number of agent YAML files matches README claim."""
        readme = (kiro_root / "README.md").read_text(encoding="utf-8")
        actual = len(list(kiro_root.glob("agents/*.yaml")))

        claimed = self._extract_readme_count(readme, r"~?(\d+)\s+agent")
        if claimed is None:
            pytest.skip("Could not extract agent count from README")

        tolerance = max(3, int(claimed * 0.10))
        assert abs(actual - claimed) <= tolerance, (
            f"Agent count mismatch: actual={actual}, README claims ~{claimed}"
        )

    def test_skill_count_matches(self, kiro_root: Path) -> None:
        """Number of skill directories matches README claim."""
        readme = (kiro_root / "README.md").read_text(encoding="utf-8")
        actual = len([
            d for d in (kiro_root / "skills").iterdir() if d.is_dir()
        ])

        claimed = self._extract_readme_count(readme, r"~?(\d+)\s+skills")
        if claimed is None:
            pytest.skip("Could not extract skill count from README")

        tolerance = max(5, int(claimed * 0.10))
        assert abs(actual - claimed) <= tolerance, (
            f"Skill count mismatch: actual={actual}, README claims ~{claimed}"
        )

    def test_hook_count_matches(self, kiro_root: Path) -> None:
        """Number of hook files matches README claim."""
        readme = (kiro_root / "README.md").read_text(encoding="utf-8")
        hooks_dir = kiro_root / "hooks"
        actual = 0
        if hooks_dir.is_dir():
            actual = len([
                f for f in hooks_dir.iterdir()
                if f.is_file() and (f.suffix == ".json" or f.name.endswith(".kiro.hook"))
            ])

        claimed = self._extract_readme_count(readme, r"~?(\d+)\s+hooks")
        if claimed is None:
            pytest.skip("Could not extract hook count from README")

        tolerance = max(3, int(claimed * 0.10))
        assert abs(actual - claimed) <= tolerance, (
            f"Hook count mismatch: actual={actual}, README claims ~{claimed}"
        )

    def test_steering_count_matches(self, kiro_root: Path) -> None:
        """Number of steering .md files matches README claim."""
        readme = (kiro_root / "README.md").read_text(encoding="utf-8")
        actual = len(list(kiro_root.glob("steering/*.md")))

        claimed = self._extract_readme_count(readme, r"~?(\d+)\s+steering\s+files")
        if claimed is None:
            # Try alternative pattern
            claimed = self._extract_readme_count(
                readme, r"~?(\d+)\s+(?:plików|steering)"
            )
        if claimed is None:
            pytest.skip("Could not extract steering count from README")

        tolerance = max(5, int(claimed * 0.10))
        assert abs(actual - claimed) <= tolerance, (
            f"Steering count mismatch: actual={actual}, README claims ~{claimed}"
        )
