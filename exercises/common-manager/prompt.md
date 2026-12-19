When two people want to swap their holidays, somebody above both of them has to approve it. To keep things quick, it should be the person closest to them. In this company, every manager has at most two people reporting directly to them.

## Your task

`boss` is the top of the organisation chart, and the value of each node is an employee number. Return the number of the **lowest person in the chart who is above both** `first` and `second`.

- Nobody is above themselves. So if one of the two works for the other, directly or not, it has to be **somebody above both of them**.
- `first` and `second` may be the same person.
- If there is no such person, because one of them is the boss or isn't in the chart, return `None`.
