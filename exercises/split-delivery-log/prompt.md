A delivery service has a list of all the deliveries for today, in the order in which they have to be made. Because it is a long list, it is cut into parts, and each part goes to a different driver.

Customers don't like to see a new face every time. So all deliveries to the **same customer** have to be in the **same part**.

## Your task

`log` lists the customer of each delivery. Cut it into **as many parts as possible**, without changing the order. For each part, return `[deliveries, customers]`: how many deliveries it has, and to how many **different** customers.

- Every delivery belongs to exactly one part, and each part is a stretch of the list without gaps.
- Return the parts in the order of the list. For an empty list, return an empty list.
