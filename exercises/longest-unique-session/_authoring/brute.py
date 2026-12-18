"""Slow but obviously correct. It must time out on the large cases."""


def longest_unique_session(pages):
    best = []
    for start in range(len(pages)):
        run = []
        for page in pages[start:]:
            if page in run:
                break
            run.append(page)
        if len(run) > len(best):
            best = run
    return best
