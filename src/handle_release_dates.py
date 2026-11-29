"""Map IMDb release years to time splits; imported, not a command."""

def split_for_year(year):
    if year == "":
        return "review"
    if 2000 <= year <= 2023:
        return "train"
    if year == 2024:
        return "validation"
    if year == 2025:
        return "test"
    return "outside_scope"
