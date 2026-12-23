"""Check a registry of (version ID, predecessor ID or None, reviewed derivative hash)."""
import re


def eligible(rows, version, audience, purpose, approval, *, in_date, redactions_checked):
    """Check references and a supplied authority record. No file or permission changes."""
    versions = {}
    retired = set()
    for key, previous, digest in rows:
        if (not isinstance(key, str) or not key.strip() or key in versions
                or not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest)):
            return False
        if previous is not None:
            if not isinstance(previous, str) or previous in retired:
                return False
            retired.add(previous)
        versions[key] = previous, digest
    for key in versions:
        visited = set()
        while key is not None:
            if key in visited or key not in versions:
                return False
            visited.add(key)
            key = versions[key][0]
    if not all(isinstance(x, str) and x.strip() for x in (version, audience, purpose)):
        return False
    return (version in versions and version not in retired and in_date is True
            and redactions_checked is True and approval == (version, versions[version][1], audience, purpose))
