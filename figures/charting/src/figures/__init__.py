import matplotlib

# Embed fonts as TrueType (Type 42) rather than Type 3, which journal PDF checks reject.
matplotlib.rcParams["pdf.fonttype"] = 42
