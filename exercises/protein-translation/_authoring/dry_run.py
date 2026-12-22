def dry_run(strand):
    answer = proteins(strand)

    def picture(text):
        codons = [text[i : i + 3] for i in range(0, len(text), 3)]
        stop = next((i for i, codon in enumerate(codons) if CODONS[codon] == "STOP"), len(codons))
        notes = {i: CODONS[codon] for i, codon in enumerate(codons) if i <= stop}
        return draw.row(f"{text} in groups of three", draw.cells(codons, "grey", notes, green=range(stop), red=[stop]), result=str(proteins(text)))

    own = "UGGUGUUAUUAAUGG"
    return answer, [
        draw.idea(
            "The strand is read in groups of three letters, called **codons**. Each codon stands for a protein, or for STOP. A dictionary holds the translation, so there is no need for a long chain of `if`.",
        ),
        draw.section(
            "1. Cut the strand into threes",
            draw.text("`range(0, len(string), 3)` gives 0, 3, 6 and so on: the start of each codon."),
            code=draw.block("def _chunkstring(string, number):"),
        ),
        draw.section(
            "2. Translate until STOP",
            picture(strand),
            draw.code(f"return {answer}"),
            draw.text("This sample has one codon only. Here is a longer strand of our own, with a STOP in it:"),
            picture(own),
            draw.legend(green="Translated", red="STOP: end here", grey="Never read"),
            draw.text("The pieces are made one at a time, when the loop asks for them. So nothing after a STOP is looked at, not even an invalid codon."),
            code=draw.block("for codon in map(of_codon, _chunkstring(strand, 3)):"),
        ),
        draw.cost("O(n)", "`n` is the length of the strand. Each codon is cut out and looked up once.", "O(n)", "The answer has one protein for every three letters."),
        draw.remember(
            "**A fixed translation belongs in a dictionary.**",
            "**`range(0, n, 3)`** walks in steps of three.",
            "**A generator** (round brackets around a `for`) makes its values one by one, so `break` saves the rest of the work.",
        ),
    ]
