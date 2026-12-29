"""One security alert on this repo cannot be closed by an upgrade, and the Gemfile says why
it cannot be reached. These tests keep that reason true.

  activesupport  GHSA-8474-xrp6-wh69  safe_constantize can be made slow by a crafted name.
                 Fixed in 8.0.5.2 / 8.1.4.1 only; CocoaPods (cocoapods-core, every release
                 up to 1.17.0) requires activesupport < 8, so the bundle stays on 7.2.

Active Support is here only because CocoaPods needs it for `pod install` on the build Mac.
Nothing ships it, no server runs it, and nothing in the bundle calls safe_constantize with a
name that comes from outside (the only callers are Active Support's own delegation, rescue
and test helpers, which CocoaPods does not use).
"""
import pathlib
import re
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOCK = (ROOT / "Gemfile.lock").read_text(encoding="utf-8")
BUNDLE = ROOT / "vendor" / "bundle"


def _specs():
    """Top-level gems of the lock file: name -> version."""
    return dict(re.findall(r"^    ([A-Za-z0-9_.-]+) \(([^)]+)\)$", LOCK, re.M))


def _needed_by(gem):
    """Names of the gems whose dependency list names `gem`."""
    owners, current = set(), None
    for line in LOCK.split("\nPLATFORMS")[0].splitlines():
        m = re.match(r"^    ([A-Za-z0-9_.-]+) \(", line)
        if m:
            current = m.group(1)
        elif current and re.match(rf"^      {re.escape(gem)}( |$)", line):
            owners.add(current)
    return owners


class DependencyGuards(unittest.TestCase):
    def test_active_support_is_only_cocoapods_tooling(self):
        self.assertEqual(_needed_by("activesupport"), {"cocoapods-core"},
                         "a new gem depends on Active Support: check whether it calls "
                         "safe_constantize before keeping the alert dismissed")
        for rails in ("rails", "railties", "actionpack", "activerecord", "activejob", "activemodel"):
            self.assertNotIn(rails, _specs(), f"{rails} is in the bundle: Active Support is no longer build tooling only")

    def test_cocoapods_still_blocks_the_fixed_release(self):
        """When CocoaPods accepts Active Support 8, move to the fixed release and delete this file."""
        cap = re.search(r"^    cocoapods-core \([^)]+\)\n(?:      .*\n)*?      activesupport \(([^)]+)\)", LOCK, re.M)
        self.assertIsNotNone(cap, "cocoapods-core no longer lists activesupport")
        self.assertIn("< 8", cap.group(1),
                      "cocoapods-core now allows Active Support 8: bundle update activesupport to 8.0.5.2 or later")

    def test_no_ruby_of_ours_constantizes(self):
        ours = subprocess.run(["git", "ls-files", "*.rb", "*Podfile", "*.podspec", "*Fastfile", "*Rakefile"],
                              cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        self.assertIn("ios/Podfile", ours)
        for rel in ours:
            self.assertNotIn("constantize", (ROOT / rel).read_text(encoding="utf-8", errors="replace"),
                             f"{rel}: constantize on Active Support 7.2 has an unfixed slowdown; see the Gemfile")

    @unittest.skipUnless(BUNDLE.is_dir(), "no vendor/bundle in this checkout")
    def test_no_bundled_gem_calls_safe_constantize(self):
        callers = []
        for path in BUNDLE.glob("ruby/*/gems/*/lib/**/*.rb"):
            gem = path.relative_to(BUNDLE).parts[3]
            if gem.startswith("activesupport-"):
                continue
            if "safe_constantize" in path.read_text(encoding="utf-8", errors="replace"):
                callers.append(str(path.relative_to(BUNDLE)))
        self.assertEqual(callers, [], "a bundled gem calls safe_constantize; read how the name gets there")

    def test_fixed_versions_stay_in_the_lock(self):
        def at_least(name, floor):
            got = tuple(int(x) for x in re.findall(r"\d+", _specs()[name])[:3])
            self.assertGreaterEqual(got, floor, f"{name} {_specs()[name]} is older than the fixed release")

        at_least("addressable", (2, 10, 0))


if __name__ == "__main__":
    unittest.main()
