A film club wants to bring together people with the same taste. There are a million films, and everyone has rated only a few of them, so the club stores just those.

## Your task

`first` and `second` are the ratings of two people. Each rating is `[film, stars]`, and each list is **sorted by film**, with every film in it at most once. Stars go from -5 for a terrible film to 5 for a great one.

For each film that **both** have rated, multiply the two ratings. Return the sum of these products.

- If there is no film that both have rated, nothing is known about their taste, so return `None`.
- That isn't the same as a sum of `0`. A rating of 0 stars is a rating like any other.
