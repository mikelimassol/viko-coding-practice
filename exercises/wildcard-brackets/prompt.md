An old printout holds nothing but brackets, and some of them are covered by ink. Under each smudge there is **one opening bracket, one closing bracket, or nothing** at all.

The brackets **should have been balanced**: every opening bracket is closed later, and every closing bracket closes one that was opened before it.

## Your task

`printout` is a string of `(`, `)` and `?`, where each `?` is a smudge. Return the **lowest number of smudges that must hide a bracket**, so that the whole printout is balanced.

- If it is balanced when all the smudges hide nothing, return 0. An empty printout is balanced too.
- If it can't be balanced, whatever is under the smudges, return `None`: the printout has a mistake.
