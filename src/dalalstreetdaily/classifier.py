from dalalstreetdaily.taxonomy import SECTOR_KEYWORDS


def classify_sector(text: str) -> str:
    haystack = text.lower()
    for keyword, sector in SECTOR_KEYWORDS.items():
        if keyword in haystack:
            return sector
    return "Diversified / Others"
