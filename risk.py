from radon.complexity import cc_visit

def risk(fn, hist):
    blocks = cc_visit(fn["code"])
    complexity = min((blocks[0].complexity if blocks else 1) / 10, 1)
    length = min((fn["end"] - fn["start"] + 1) / 80, 1)
    return (0.4 * complexity + 0.2 * length
            + 0.2 * hist["recent"] + 0.2 * hist["ai"])