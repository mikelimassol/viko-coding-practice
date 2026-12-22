def dry_run(word, candidates):
    answer = find_anagrams(word, candidates)
    key = _letters(word)
    figures = [draw.row(f"The word itself: {word}", draw.cells(key, "blue"))]
    for candidate in candidates:
        letters = _letters(candidate)
        same = letters == key
        itself = candidate.lower() == word.lower()
        verdict = "the same word, which doesn't count" if itself else "the same letters: an anagram" if same else "other letters"
        figures.append(draw.row(f"{candidate}: {verdict}", draw.cells(letters, "green" if same and not itself else "red")))
    return answer, [
        draw.idea(
            "Two words are **anagrams** if they use exactly the same letters in another order. Comparing letters one by one in any order is messy.",
            "The trick: **sort the letters of both words**. If the words are anagrams, the sorted letters are identical. The sorted letters are like a fingerprint of the word.",
        ),
        draw.section(
            "1. Make the fingerprint",
            draw.text("`lower()` comes first, so that capital and small letters count as the same."),
            draw.code(f"sorted({word.lower()!r}) = {key}"),
            code=draw.block("def _letters(word):"),
        ),
        draw.section(
            "2. Compare every candidate with it",
            *figures,
            draw.legend(blue="What we look for", green="An anagram", red="Not an anagram"),
            code=draw.block("return [candidate", "if candidate.lower() != word.lower()]"),
        ),
        draw.section(
            "3. The answer",
            draw.text("The second `if` leaves out the word itself: a word is not its own anagram."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(c × k log k)", "`c` is the number of candidates and `k` the length of a word. Sorting k letters takes `k log k` steps, a little more than k, and we do it for each candidate.", "O(k)", "Only the sorted letters of the words being compared are kept, besides the answer."),
        draw.remember(
            "**Same letters? Sort both and compare.** Counting the letters works too.",
            "**Ignore capitals** by changing everything to small letters first.",
            "**The word itself** is not an anagram, not even in other capitals.",
        ),
    ]
