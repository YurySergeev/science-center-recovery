"""Privacy check for the public results bundle (science-center-recovery).

The public site may show results, not the ASTC data. A bundle is a dict: file name -> JSON-ready object.
check_bundle() looks at every key and value and returns a list of problems (empty = fine):

  1. no identifiers: no key named like an id or a name, nothing like an organization id (O0123),
     no organization name (when `names` is given)
  2. no original units: a number above 10 is only allowed when one of the keys above it is a count key
     (n, years, matrix, ...); indexes, shares, scores and p-values are all small
  3. groups of at least 5: an object whose n is under 5 carries no value (median, shares, ...); a year whose
     n_year is under 5 has None in every per-year list
  4. association rules: n_if and n_both at least 5
  5. no number with more than 4 decimals, no NaN or infinity
"""
import math
import re

MIN_N = 5
ID_PATTERN = re.compile(r"\bO\d{4}\b")
FORBIDDEN_KEYS = {"org_id", "org", "orgs", "organization", "organizations", "name", "names", "record", "city"}
COUNT_KEYS = {"n", "n_if", "n_both", "n_year", "tested_n", "years", "fy", "matrix", "composition", "headline",
              "rule_counts", "boot", "seeds", "folds"}
VALUE_KEYS = {"median", "q25", "q75", "late_median", "shares", "mean", "value", "mae", "mase", "low", "high"}


def _norm(text) -> str:
    """Lower case, letters and digits only, single spaces: 'Great Lakes Science Center' -> 'great lakes science center'."""
    return " ".join(re.sub(r"[^\w]+", " ", str(text).lower()).split())


def _where(path) -> str:
    return "/".join(str(p) for p in path) or "(top)"


def _dicts(obj, path=()):
    """Every dict in obj with its path."""
    if isinstance(obj, dict):
        yield path, obj
        for k, v in obj.items():
            yield from _dicts(v, path + (k,))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from _dicts(v, path + (i,))


def _leaves(obj, path=()):
    """Every value that is not a dict or a list, with its path."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _leaves(v, path + (k,))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from _leaves(v, path + (i,))
    else:
        yield path, obj


def _filled(v) -> bool:
    """True when anything other than None is in v."""
    if v is None:
        return False
    if isinstance(v, dict):
        return any(_filled(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return any(_filled(x) for x in v)
    return True


def check_bundle(bundle: dict, names=()) -> list[str]:
    """Problems found in the bundle (empty list = it may be published). names: organization names and aliases
    (reference/org_links.csv) - a text value equal to a name, or containing a name of 3 or more words, is a problem."""
    problems = []
    whole = {_norm(n) for n in names if len(_norm(n)) >= 4}
    long = [n for n in whole if len(n.split()) >= 3]

    for path, d in _dicts(bundle):
        for k in d:
            if str(k).lower() in FORBIDDEN_KEYS:
                problems.append(f"{_where(path + (k,))}: key '{k}' looks like an organization identifier")
            if ID_PATTERN.search(str(k)):
                problems.append(f"{_where(path + (k,))}: key looks like an organization id")
        n = d.get("n")
        if isinstance(n, int) and not isinstance(n, bool) and n < MIN_N:
            for k in sorted(VALUE_KEYS & set(d)):
                if _filled(d[k]):
                    problems.append(f"{_where(path + (k,))}: value from only {n} organizations")
        n_year = d.get("n_year")
        if isinstance(n_year, list):
            for k in sorted(VALUE_KEYS & set(d)):
                if isinstance(d[k], list):
                    for i, (count, v) in enumerate(zip(n_year, d[k])):
                        if count < MIN_N and v is not None:
                            problems.append(f"{_where(path + (k, i))}: value from only {count} organizations")
        for k in ("n_if", "n_both"):
            if isinstance(d.get(k), int) and d[k] < MIN_N:
                problems.append(f"{_where(path + (k,))}: rule matches only {d[k]} organizations")

    for path, v in _leaves(bundle):
        where = _where(path)
        if isinstance(v, str):
            if ID_PATTERN.search(v):
                problems.append(f"{where}: '{v}' looks like an organization id")
            t = _norm(v)
            if t in whole or any(n in t for n in long):
                problems.append(f"{where}: '{v}' contains an organization name")
        elif v is None or isinstance(v, bool):
            continue
        elif isinstance(v, (int, float)):
            if isinstance(v, float) and not math.isfinite(v):
                problems.append(f"{where}: {v} is not a number")
                continue
            if abs(v) > 10 and not any(str(p) in COUNT_KEYS for p in path):
                problems.append(f"{where}: {v} is above 10 outside a count - original units?")
            if isinstance(v, float) and abs(v - round(v, 4)) > 1e-12:
                problems.append(f"{where}: {v} has more than 4 decimals")
        else:
            problems.append(f"{where}: unexpected type {type(v).__name__}")
    return problems
