def validate(profile):
    missing = []

    if not profile.get("age"):
        missing.append("age")
    if not profile.get("gender"):
        missing.append("gender")
    if len(profile.get("symptoms", [])) < 2:
        missing.append("more symptoms")

    return missing


def is_ambiguous(ranked):
    if len(ranked) < 2:
        return False
    if ranked[0][1] == 0:
        return True

    ratio = ranked[1][1] / ranked[0][1]
    return ratio > 0.85
